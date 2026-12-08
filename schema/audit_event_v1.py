"""AuditEvent v1 schema used by repository v5."""

AUDIT_EVENT_V1 = {
    "schema_version": "v5/audit-event/1",
    "required": [
        "event_id",
        "event",
        "record_id",
        "repository_version",
        "timestamp",
        "payload",
    ],
}
