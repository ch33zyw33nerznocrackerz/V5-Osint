"""Transparent v5 reports derived only from repository records."""

from __future__ import annotations

from repository.api import Repository
from analysis.timeline import build_timeline
from analysis.network import build_network


def evidence_report(repository: Repository) -> dict:
    findings: list[dict] = []
    for finding_id, finding in repository.findings.items():
        findings.append(
            {
                "claim": finding["claim"],
                "classification": finding["classification"],
                "finding_id": finding_id,
                "evidence": [
                    repository.get_evidence(evidence_id)
                    for evidence_id in finding["evidence_ids"]
                ],
                "classification_history": repository.get_classification_history(finding_id),
                "annotations": repository.get_annotations(finding_id),
            }
        )

    unknowns = [
        unknown
        for unknown in repository.list_unknowns()
        if unknown["status"] == "UNKNOWN"
    ]
    contradictions = [
        finding
        for finding in findings
        if finding["classification"] == "CONTRADICTED"
    ]

    repository.record_event(
        "REPORT_GENERATED",
        "REPORT",
        {
            "finding_count": len(findings),
            "unknown_count": len(unknowns),
            "contradiction_count": len(contradictions),
        },
    )
    return {
        "repository_version": "v5",
        "target_manifests": [
            repository.get_target_manifest(manifest_id)
            for manifest_id in repository.manifests
        ],
        "collection_events": [
            event
            for record_id in repository.collection_events
            for event in repository.get_collection_events(record_id)
        ],
        "findings": findings,
        "unknowns": unknowns,
        "contradictions": contradictions,
        "timeline": build_timeline(repository),
        "network": build_network(repository),
        "evidence_is_authoritative": True,
        "ai_products_are_not_evidence": True,
    }
