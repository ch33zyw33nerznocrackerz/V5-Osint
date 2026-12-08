"""Evidence-linked analytical product records.

These records are derived observations. They are never evidence and never
rewrite the evidence or findings that produced them.
"""

from __future__ import annotations

from repository.api import Repository


def create_analytical_product(
    repository: Repository,
    *,
    product_type: str,
    evidence_ids: list[str],
    analyst: str,
    text: str,
) -> str:
    if product_type not in {"RiskAssessment", "BehavioralAnalysis", "FinancialAnalysis", "OSINTAnalysis"}:
        raise ValueError(f"Unsupported analytical product: {product_type}")

    missing = [evidence_id for evidence_id in evidence_ids if evidence_id not in repository.evidence]
    if missing:
        raise ValueError(f"Unknown evidence IDs: {', '.join(missing)}")

    target_id = evidence_ids[0]
    annotation_id = repository.add_annotation(
        target_id=target_id,
        author=analyst,
        text=f"[{product_type}] {text}",
    )
    repository.record_event(
        "ANALYTICAL_PRODUCT_CREATED",
        target_id,
        {
            "product_type": product_type,
            "annotation_id": annotation_id,
            "evidence_ids": evidence_ids,
            "analyst": analyst,
            "evidence_bound": True,
        },
    )
    return annotation_id
