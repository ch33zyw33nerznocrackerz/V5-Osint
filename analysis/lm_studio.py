"""LM Studio analysis adapter for evidence-derived analytical products only."""

from __future__ import annotations

import json
import urllib.request

from config.settings import settings
from repository.api import Repository


def analyze_evidence(
    repository: Repository,
    evidence_ids: list[str],
    instruction: str,
    analyst: str = "AN-001",
) -> str:
    missing = [evidence_id for evidence_id in evidence_ids if evidence_id not in repository.evidence]
    if missing:
        raise ValueError(f"Unknown evidence IDs: {', '.join(missing)}")
    if not settings.model_name:
        raise RuntimeError("V5_MODEL_NAME must identify a loaded LM Studio model")

    evidence_text = "\n\n".join(
        f"<EVIDENCE id={evidence_id}>{repository.get_evidence(evidence_id)['content']}</EVIDENCE>"
        for evidence_id in evidence_ids
    )
    request_payload = {
        "model": settings.model_name,
        "temperature": 0,
        "messages": [
            {
                "role": "system",
                "content": (
                    "You are an analytical assistant, not an evidence source. "
                    "Base observations only on the supplied evidence. "
                    "Explicitly state uncertainty and contradictions. "
                    "Return no claims without evidence citations."
                ),
            },
            {
                "role": "user",
                "content": f"{instruction}\n\n{evidence_text}",
            },
        ],
    }
    url = f"{settings.lm_studio_endpoint.rstrip('/')}/v1/chat/completions"
    request = urllib.request.Request(
        url,
        data=json.dumps(request_payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "Accept": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=settings.lm_studio_timeout_seconds) as response:
        response_payload = json.loads(response.read().decode("utf-8"))

    analysis = response_payload["choices"][0]["message"]["content"]
    target_id = evidence_ids[0]
    repository.add_annotation(
        target_id=target_id,
        author=analyst,
        text=analysis,
    )
    for evidence_id in evidence_ids:
        repository.record_event(
            "AI_ANALYSIS_GENERATED",
            evidence_id,
            {
                "model": settings.model_name,
                "analyst": analyst,
                "instruction": instruction,
                "target_id": target_id,
            },
        )
    return analysis
