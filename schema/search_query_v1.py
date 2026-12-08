"""SearchQueryRecord v1 schema used by repository v5."""

SEARCH_QUERY_V1 = {
    "schema_version": "v5/search-query/1",
    "required": [
        "query_id",
        "manifest_id",
        "target_id",
        "query_text",
        "collector",
        "executed_at",
        "schema_version",
    ],
}
