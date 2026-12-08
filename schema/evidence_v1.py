"""EvidenceRecord v1 schema used by repository v5."""

EVIDENCE_V1 = {
    "schema_version": "v5/evidence/1",
    "required": [
        "evidence_id",
        "content",
        "source_url",
        "source_type",
        "collected_at",
        "collector",
        "hash",
        "schema_version",
    ],
}
