"""EvidenceLinkRecord v1 schema used by repository v5."""

EVIDENCE_LINK_V1 = {
    "schema_version": "v5/evidence-link/1",
    "required": [
        "link_id",
        "query_id",
        "collection_event_id",
        "evidence_id",
        "linked_at",
        "schema_version",
    ],
}
