"""AnnotationRecord v1 schema used by repository v5."""

ANNOTATION_V1 = {
    "schema_version": "v5/annotation/1",
    "required": ["annotation_id", "target_id", "author", "text", "created_at", "schema_version"],
}
