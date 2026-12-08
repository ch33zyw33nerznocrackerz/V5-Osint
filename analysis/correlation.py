"""Minimal evidence correlation analysis."""

from __future__ import annotations

from repository.api import Repository


def correlate_shared_urls(repository: Repository) -> list[dict]:
    correlations: list[dict] = []
    evidence = list(repository.evidence.items())
    for index, (first_id, first) in enumerate(evidence):
        for second_id, second in evidence[index + 1 :]:
            if first["source_url"] == second["source_url"]:
                correlations.append(
                    {
                        "evidence_ids": [first_id, second_id],
                        "correlation": "SHARED_SOURCE_URL",
                        "source_url": first["source_url"],
                    }
                )
    return correlations
