"""Evidence-linked network graph projections."""

from __future__ import annotations

from repository.api import Repository


def build_network(repository: Repository) -> dict:
    nodes: dict[str, dict] = {}
    edges: list[dict] = []

    for evidence_id, evidence in repository.evidence.items():
        nodes[evidence_id] = {
            "id": evidence_id,
            "type": "Evidence",
            "source_url": evidence["source_url"],
        }

    for finding_id, finding in repository.findings.items():
        nodes[finding_id] = {"id": finding_id, "type": "Finding", "claim": finding["claim"]}
        for evidence_id in finding["evidence_ids"]:
            edges.append(
                {
                    "source": finding_id,
                    "target": evidence_id,
                    "relationship": "SUPPORTED_BY",
                }
            )

    for relationship in repository.relationships:
        edges.append(
            {
                "source": relationship["source_id"],
                "target": relationship["target_id"],
                "relationship": relationship["relationship"],
            }
        )

    return {"nodes": list(nodes.values()), "edges": edges}
