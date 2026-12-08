"""TargetManifest v1 schema used by repository v5."""

TARGET_MANIFEST_V1 = {
    "schema_version": "v5/target-manifest/1",
    "required": [
        "manifest_id",
        "submitted_at",
        "submitted_by",
        "targets",
        "schema_version",
    ],
}
