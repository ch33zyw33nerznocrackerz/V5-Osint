{
  "data": [
    {
      "event_id": "e1",
      "event_type": "EvidenceCreated",
      "record_id": "EV-000001",
      "payload": {
        "evidence_id": "EV-000001",
        "content": "...",
        "source_url": "...",
        "source_type": "...",
        "collected_at": "...",
        "collector": "...",
        "metadata": {},
        "hash": "...",
        "schema_version": "v5/evidence/1"
      },
      "timestamp": "...",
      "previous_hash": "0000000000000000000000000000000000000000000000000000000000000000"
    },
    {
      "event_id": "e2",
      "event_type": "FindingCreated",
      "record_id": "FD-000001",
      "payload": {
        "finding_id": "FD-000001",
        "claim": "...",
        "evidence_ids": ["EV-000001"],
        "classification": "UNVERIFIED",
        "schema_version": "v5/finding/1"
      },
      "timestamp": "...",
      "previous_hash": "..."
    }
  ]
}
