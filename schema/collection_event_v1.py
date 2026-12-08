"""CollectionEvent v1 schema used by repository v5."""

COLLECTION_EVENT_V1 = {
    "schema_version": "v5/collection-event/1",
    "required": [
        "event_id",
        "event_type",
        "timestamp",
        "collector",
        "schema_version",
    ],
}
