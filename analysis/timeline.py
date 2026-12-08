"""Chronological timeline projections derived from preserved evidence."""

from __future__ import annotations

from repository.api import Repository


def build_timeline(repository: Repository) -> list[dict]:
    """Return evidence in collection-time order without changing stored records."""
    timeline = [
        {
            "timestamp": record["collected_at"],
            "evidence_id": evidence_id,
            "source_url": record["source_url"],
            "source_type": record["source_type"],
        }
        for evidence_id, record in repository.evidence.items()
    ]
    timeline.sort(key=lambda item: item["timestamp"])
    return timeline
