"""VerificationRecord v1 schema used by repository v5."""

VERIFICATION_V1 = {
    "schema_version": "v5/verification/1",
    "required": [
        "verification_id",
        "target_record",
        "verification_status",
        "verified_at",
        "verified_by",
        "supporting_evidence",
        "contradicting_evidence",
        "unknown_dependencies",
        "reasoning_summary",
        "confidence",
        "parent_verification",
        "schema_version",
    ],
}
