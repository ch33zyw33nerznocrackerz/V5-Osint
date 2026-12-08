"""Append-only, event-sourced repository API for v5."""

from __future__ import annotations

import hashlib
import json
import os
from copy import deepcopy
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable
from uuid import uuid4


CLASSIFICATIONS = {
    "SUPPORTED",
    "UNSUPPORTED",
    "CONTRADICTED",
    "UNVERIFIED",
    "HISTORICAL",
    "SUPERSEDED",
    "INCONCLUSIVE",
    "CORROBORATED",
}

VERIFICATION_STATUSES = {
    "SUPPORTED",
    "UNSUPPORTED",
    "CONTRADICTED",
    "UNVERIFIED",
    "HISTORICAL",
    "SUPERSEDED",
    "INCONCLUSIVE",
    "CORROBORATED",
}

VERIFICATION_CONFIDENCE = {"LOW", "MEDIUM", "HIGH"}


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


class Repository:
    """Preservation-focused repository backed by an append-only JSONL event log."""

    def __init__(self, storage_dir: str | Path = "storage") -> None:
        self.repository_version = "v5"
        self.storage_dir = Path(storage_dir)
        self.storage_dir.mkdir(parents=True, exist_ok=True)
        self.event_path = self.storage_dir / "events.jsonl"
        self.event_path.touch(exist_ok=True)
        self.events = self._read_events()
        self._rebuild_state()

    def _read_events(self) -> list[dict[str, Any]]:
        events: list[dict[str, Any]] = []
        with self.event_path.open("r", encoding="utf-8") as handle:
            for line_number, line in enumerate(handle, start=1):
                if not line.strip():
                    continue
                try:
                    events.append(json.loads(line))
                except json.JSONDecodeError as exc:
                    raise ValueError(
                        f"Invalid JSON in repository event log at line {line_number}"
                    ) from exc
        return events

    def _append_event(self, event_type: str, record_id: str, payload: dict[str, Any]) -> dict[str, Any]:
        immutable_payload = deepcopy(payload)
        previous_hash = self.events[-1].get("event_hash") if self.events else "0" * 64
        unsigned = {
            "event": event_type,
            "record_id": record_id,
            "repository_version": self.repository_version,
            "timestamp": utc_now(),
            "payload": immutable_payload,
            "previous_hash": previous_hash,
        }
        event_hash = hashlib.sha256(
            json.dumps(unsigned, sort_keys=True, ensure_ascii=False).encode("utf-8")
        ).hexdigest()
        event = {
            "event_id": uuid4().hex,
            **unsigned,
            "event_hash": event_hash,
        }
        with self.event_path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(event, sort_keys=True, ensure_ascii=False) + "\n")
            handle.flush()
            os.fsync(handle.fileno())
        self.events.append(event)
        self._rebuild_state()
        return event

    def _rebuild_state(self) -> None:
        self.evidence: dict[str, dict[str, Any]] = {}
        self.findings: dict[str, dict[str, Any]] = {}
        self.annotations: dict[str, list[dict[str, Any]]] = {}
        self.unknowns: dict[str, dict[str, Any]] = {}
        self.relationships: list[dict[str, Any]] = []
        self.classifications: dict[str, list[dict[str, Any]]] = {}
        self.audit: dict[str, list[dict[str, Any]]] = {}
        self.retired: dict[str, dict[str, Any]] = {}
        self.verifications: dict[str, list[dict[str, Any]]] = {}
        self.manifests: dict[str, dict[str, Any]] = {}
        self.collection_events: dict[str, list[dict[str, Any]]] = {}
        self.search_queries: dict[str, dict[str, Any]] = {}
        self.evidence_links: dict[str, dict[str, Any]] = {}

        for event in self.events:
            event_type = event["event"]
            record_id = event["record_id"]
            payload = event["payload"]
            self.audit.setdefault(record_id, []).append(event)

            if event_type == "EvidenceCreated":
                self.evidence[record_id] = deepcopy(payload)
            elif event_type == "FindingCreated":
                self.findings[record_id] = deepcopy(payload)
            elif event_type == "AnnotationAdded":
                self.annotations.setdefault(record_id, []).append(deepcopy(payload))
            elif event_type == "UnknownCreated":
                self.unknowns[record_id] = deepcopy(payload)
            elif event_type == "UnknownResolved":
                self.unknowns[record_id]["status"] = "RESOLVED"
                self.unknowns[record_id]["resolution_evidence_id"] = payload["evidence_id"]
                self.unknowns[record_id]["resolved_at"] = event["timestamp"]
            elif event_type in {"RelationshipCreated", "EvidenceLinked"}:
                self.relationships.append(deepcopy(payload))
            elif event_type in {"FindingClassified", "ClassificationAdded"}:
                self.classifications.setdefault(record_id, []).append(deepcopy(payload))
                if record_id in self.findings:
                    self.findings[record_id]["classification"] = payload["classification"]
            elif event_type == "RecordRetired":
                self.retired[record_id] = deepcopy(payload)
            elif event_type == "VerificationCreated":
                self.verifications.setdefault(record_id, []).append(deepcopy(payload))
            elif event_type == "TargetManifestCreated":
                self.manifests[record_id] = deepcopy(payload)
            elif event_type in {"SearchExecuted", "CollectionEventRecorded", "PageFetched"}:
                self.collection_events.setdefault(record_id, []).append(deepcopy(payload))
            elif event_type == "SearchQueryExecuted":
                self.search_queries[record_id] = deepcopy(payload)
            elif event_type == "EvidenceLinkCreated":
                self.evidence_links[record_id] = deepcopy(payload)

    def _next_id(self, prefix: str, existing: Iterable[str]) -> str:
        highest = 0
        for record_id in existing:
            suffix = record_id.rsplit("-", 1)[-1]
            if suffix.isdigit():
                highest = max(highest, int(suffix))
        return f"{prefix}-{highest + 1:06d}"

    def add_evidence(
        self,
        content: str,
        source_url: str,
        source_type: str,
        collector: str,
        metadata: dict[str, Any] | None = None,
    ) -> str:
        if not isinstance(content, str):
            raise TypeError("content must be a string")
        evidence_id = self._next_id("EV", self.evidence)
        digest = hashlib.sha256(content.encode("utf-8")).hexdigest()
        payload = {
            "evidence_id": evidence_id,
            "content": content,
            "source_url": source_url,
            "source_type": source_type,
            "collected_at": utc_now(),
            "collector": collector,
            "metadata": metadata or {},
            "hash": digest,
            "schema_version": "v5/evidence/1",
        }
        self._append_event("EvidenceCreated", evidence_id, payload)
        self.record_event("EvidenceIngested", evidence_id)
        return evidence_id

    def get_evidence(self, evidence_id: str) -> dict[str, Any]:
        if evidence_id not in self.evidence:
            raise KeyError(f"Unknown evidence ID: {evidence_id}")
        return deepcopy(self.evidence[evidence_id])

    def verify_evidence(self, evidence_id: str) -> bool:
        """Verify stored bytes against the collection hash.

        This is integrity verification only. It does not determine whether the
        collected artifact is true, reliable, authentic, significant, or false.
        """
        record = self.get_evidence(evidence_id)
        actual = hashlib.sha256(record["content"].encode("utf-8")).hexdigest()
        valid = actual == record["hash"]
        event_type = "EvidenceIntegrityVerified" if valid else "EvidenceIntegrityFailed"
        self.record_event(event_type, evidence_id, {"result": valid})
        return valid

    def verify_event_log(self) -> bool:
        previous_hash = "0" * 64
        for event in self.events:
            if event.get("previous_hash") != previous_hash:
                return False
            unsigned = {
                "event": event["event"],
                "record_id": event["record_id"],
                "repository_version": event["repository_version"],
                "timestamp": event["timestamp"],
                "payload": event["payload"],
                "previous_hash": event["previous_hash"],
            }
            actual_hash = hashlib.sha256(
                json.dumps(unsigned, sort_keys=True, ensure_ascii=False).encode("utf-8")
            ).hexdigest()
            if actual_hash != event.get("event_hash"):
                return False
            previous_hash = event["event_hash"]
        return True

    def find_duplicate_evidence(self, content: str) -> list[str]:
        digest = hashlib.sha256(content.encode("utf-8")).hexdigest()
        return [
            evidence_id
            for evidence_id, record in self.evidence.items()
            if record["hash"] == digest
        ]

    def search_evidence(self, text: str) -> list[str]:
        needle = text.lower()
        return [
            evidence_id
            for evidence_id, record in self.evidence.items()
            if needle in record["content"].lower()
            or needle in record["source_url"].lower()
            or needle in record["source_type"].lower()
        ]

    def add_finding(self, claim: str, evidence_ids: list[str] | None = None) -> str:
        evidence_ids = evidence_ids or []
        missing = [item for item in evidence_ids if item not in self.evidence]
        if missing:
            raise ValueError(f"Unknown evidence IDs: {', '.join(missing)}")
        finding_id = self._next_id("FD", self.findings)
        payload = {
            "finding_id": finding_id,
            "claim": claim,
            "evidence_ids": list(evidence_ids),
            "classification": "UNVERIFIED",
            "schema_version": "v5/finding/1",
        }
        self._append_event("FindingCreated", finding_id, payload)
        self.record_event("FindingIngested", finding_id)
        for evidence_id in evidence_ids:
            self._append_event(
                "EvidenceLinked",
                finding_id,
                {
                    "source_id": finding_id,
                    "target_id": evidence_id,
                    "relationship": "SUPPORTED_BY",
                    "schema_version": "v5/relationship/1",
                },
            )
        return finding_id

    def get_finding(self, finding_id: str) -> dict[str, Any]:
        if finding_id not in self.findings:
            raise KeyError(f"Unknown finding ID: {finding_id}")
        return deepcopy(self.findings[finding_id])

    def classify_finding(self, finding_id: str, classification: str) -> dict[str, Any]:
        return self.add_classification(finding_id, classification)

    def add_classification(
        self,
        target_id: str,
        classification: str,
        analyst: str | None = None,
    ) -> dict[str, Any]:
        if target_id not in self.findings:
            raise KeyError(f"Unknown finding ID: {target_id}")
        classification = classification.upper()
        if classification not in CLASSIFICATIONS:
            raise ValueError(
                f"Unsupported classification. Allowed: {', '.join(sorted(CLASSIFICATIONS))}"
            )
        payload = {
            "classification": classification,
            "analyst": analyst,
            "timestamp": utc_now(),
            "schema_version": "v5/classification/1",
        }
        event = self._append_event("ClassificationAdded", target_id, payload)
        return event

    def get_finding_history(self, finding_id: str) -> list[str]:
        return [
            event["classification"]
            for event in self.classifications.get(finding_id, [])
        ]

    def get_classification_history(self, target_id: str) -> list[dict[str, Any]]:
        return [deepcopy(event) for event in self.classifications.get(target_id, [])]

    def add_verification(
        self,
        target_record: str,
        verification_status: str,
        verified_by: str,
        supporting_evidence: list[str] | None = None,
        contradicting_evidence: list[str] | None = None,
        unknown_dependencies: list[str] | None = None,
        reasoning_summary: str = "",
        confidence: str = "MEDIUM",
        parent_verification: str | None = None,
    ) -> str:
        """Add an immutable verification record for a finding or other record."""
        known_records = set(self.evidence) | set(self.findings) | set(self.unknowns)
        if target_record not in known_records:
            raise KeyError(f"Unknown target record ID: {target_record}")

        verification_status = verification_status.upper()
        confidence = confidence.upper()
        if verification_status not in VERIFICATION_STATUSES:
            raise ValueError(
                f"Unsupported verification status. Allowed: {', '.join(sorted(VERIFICATION_STATUSES))}"
            )
        if confidence not in VERIFICATION_CONFIDENCE:
            raise ValueError(
                f"Unsupported confidence. Allowed: {', '.join(sorted(VERIFICATION_CONFIDENCE))}"
            )

        supporting = list(supporting_evidence or [])
        contradicting = list(contradicting_evidence or [])
        unknowns = list(unknown_dependencies or [])
        evidence_ids = set(supporting) | set(contradicting)
        missing_evidence = [item for item in evidence_ids if item not in self.evidence]
        if missing_evidence:
            raise KeyError(f"Unknown evidence IDs: {', '.join(missing_evidence)}")
        missing_unknowns = [item for item in unknowns if item not in self.unknowns]
        if missing_unknowns:
            raise KeyError(f"Unknown unknown IDs: {', '.join(missing_unknowns)}")
        if parent_verification is not None:
            all_verifications = {
                verification["verification_id"]
                for history in self.verifications.values()
                for verification in history
            }
            if parent_verification not in all_verifications:
                raise KeyError(f"Unknown parent verification ID: {parent_verification}")

        existing_count = sum(
            len(history)
            for history in self.verifications.values()
        )
        verification_id = f"VER-{existing_count + 1:06d}"
        payload = {
            "verification_id": verification_id,
            "target_record": target_record,
            "verification_status": verification_status,
            "verified_at": utc_now(),
            "verified_by": verified_by,
            "supporting_evidence": supporting,
            "contradicting_evidence": contradicting,
            "unknown_dependencies": unknowns,
            "reasoning_summary": reasoning_summary,
            "confidence": confidence,
            "parent_verification": parent_verification,
            "schema_version": "v5/verification/1",
        }
        self._append_event("VerificationCreated", target_record, payload)
        self.record_event(
            "VERIFICATION_RECORDED",
            target_record,
            {"verification_id": verification_id},
        )
        return verification_id

    def get_verifications(self, target_record: str) -> list[dict[str, Any]]:
        return [
            deepcopy(verification)
            for verification in self.verifications.get(target_record, [])
        ]

    def add_target_manifest(
        self,
        targets: list[dict[str, Any]],
        submitted_by: str = "Administrator",
    ) -> str:
        if not isinstance(targets, list) or not targets:
            raise ValueError("targets must be a non-empty list")

        normalized: list[dict[str, Any]] = []
        used_ids: set[str] = set()
        for target in targets:
            if not isinstance(target, dict):
                raise TypeError("Each target must be an object")
            target_id = target.get("target_id")
            target_type = target.get("type")
            display_name = target.get("display_name")
            aliases = target.get("aliases", [])
            if not target_id or not target_type or not display_name:
                raise ValueError(
                    "Each target requires target_id, type, and display_name"
                )
            if target_id in used_ids:
                raise ValueError(f"Duplicate target_id: {target_id}")
            if not isinstance(aliases, list):
                raise TypeError("aliases must be a list")
            used_ids.add(target_id)
            normalized.append(
                {
                    "target_id": target_id,
                    "type": target_type,
                    "display_name": display_name,
                    "aliases": list(aliases),
                }
            )

        existing_count = sum(1 for manifest in self.manifests)
        manifest_id = f"MAN-{existing_count + 1:06d}"
        payload = {
            "manifest_id": manifest_id,
            "submitted_at": utc_now(),
            "submitted_by": submitted_by,
            "targets": normalized,
            "schema_version": "v5/target-manifest/1",
        }
        self._append_event("TargetManifestCreated", manifest_id, payload)
        self.record_event("TargetManifestSubmitted", manifest_id, {"target_count": len(normalized)})
        return manifest_id

    def get_target_manifest(self, manifest_id: str) -> dict[str, Any]:
        if manifest_id not in self.manifests:
            raise KeyError(f"Unknown target manifest ID: {manifest_id}")
        return deepcopy(self.manifests[manifest_id])

    def record_collection_event(
        self,
        event_type: str,
        collector: str,
        record_id: str = "COLLECTION",
        query: str | None = None,
        result_count: int | None = None,
        evidence_ids: list[str] | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> str:
        allowed_types = {"SEARCH_EXECUTED", "PAGE_FETCHED", "COLLECTION_INGESTED", "COLLECTION_FAILED"}
        if event_type not in allowed_types:
            raise ValueError(f"Unsupported collection event type: {event_type}")
        if result_count is not None and result_count < 0:
            raise ValueError("result_count cannot be negative")

        existing_count = sum(
            len(events)
            for events in self.collection_events.values()
        )
        event_id = f"COL-{existing_count + 1:06d}"
        payload = {
            "event_id": event_id,
            "event_type": event_type,
            "query": query,
            "timestamp": utc_now(),
            "result_count": result_count,
            "collector": collector,
            "evidence_ids": list(evidence_ids or []),
            "metadata": metadata or {},
            "schema_version": "v5/collection-event/1",
        }
        self._append_event("CollectionEventRecorded", record_id, payload)
        return event_id

    def get_collection_events(self, record_id: str = "COLLECTION") -> list[dict[str, Any]]:
        return [
            deepcopy(event)
            for event in self.collection_events.get(record_id, [])
        ]

    def add_search_query(
        self,
        manifest_id: str,
        target_id: str,
        query_text: str,
        collector: str = "search_adapter_v1",
    ) -> str:
        if manifest_id not in self.manifests:
            raise KeyError(f"Unknown target manifest ID: {manifest_id}")
        manifest = self.manifests[manifest_id]
        target_ids = {
            target["target_id"]
            for target in manifest["targets"]
        }
        if target_id not in target_ids:
            raise KeyError(
                f"Unknown target ID {target_id} for manifest {manifest_id}"
            )
        if not isinstance(query_text, str) or not query_text.strip():
            raise ValueError("query_text must be a non-empty string")
        if not isinstance(collector, str) or not collector.strip():
            raise ValueError("collector must be a non-empty string")

        existing_count = len(self.search_queries)
        query_id = f"QRY-{existing_count + 1:06d}"
        payload = {
            "query_id": query_id,
            "manifest_id": manifest_id,
            "target_id": target_id,
            "query_text": query_text,
            "collector": collector,
            "executed_at": utc_now(),
            "schema_version": "v5/search-query/1",
        }
        self._append_event("SearchQueryExecuted", query_id, payload)
        self.record_collection_event(
            event_type="SEARCH_EXECUTED",
            collector=collector,
            record_id=query_id,
            query=query_text,
        )
        return query_id

    def get_search_query(self, query_id: str) -> dict[str, Any]:
        if query_id not in self.search_queries:
            raise KeyError(f"Unknown search query ID: {query_id}")
        return deepcopy(self.search_queries[query_id])

    def list_search_queries(self) -> list[dict[str, Any]]:
        return [
            deepcopy(query)
            for query in self.search_queries.values()
        ]

    def add_evidence_link(
        self,
        query_id: str,
        collection_event_id: str,
        evidence_id: str,
    ) -> str:
        if query_id not in self.search_queries:
            raise KeyError(f"Unknown search query ID: {query_id}")
        if evidence_id not in self.evidence:
            raise KeyError(f"Unknown evidence ID: {evidence_id}")

        known_collection_events = {
            event["event_id"]
            for events in self.collection_events.values()
            for event in events
        }
        if collection_event_id not in known_collection_events:
            raise KeyError(
                f"Unknown collection event ID: {collection_event_id}"
            )

        existing_count = len(self.evidence_links)
        link_id = f"EL-{existing_count + 1:06d}"
        payload = {
            "link_id": link_id,
            "query_id": query_id,
            "collection_event_id": collection_event_id,
            "evidence_id": evidence_id,
            "linked_at": utc_now(),
            "schema_version": "v5/evidence-link/1",
        }
        self._append_event("EvidenceLinkCreated", link_id, payload)
        self.record_event(
            "EVIDENCE_LINKED",
            evidence_id,
            {
                "link_id": link_id,
                "query_id": query_id,
                "collection_event_id": collection_event_id,
            },
        )
        return link_id

    def get_evidence_link(self, link_id: str) -> dict[str, Any]:
        if link_id not in self.evidence_links:
            raise KeyError(f"Unknown evidence link ID: {link_id}")
        return deepcopy(self.evidence_links[link_id])

    def get_evidence_links(self, evidence_id: str | None = None) -> list[dict[str, Any]]:
        links = self.evidence_links.values()
        if evidence_id is not None:
            links = [
                link
                for link in links
                if link["evidence_id"] == evidence_id
            ]
        return [deepcopy(link) for link in links]

    def add_annotation(self, target_id: str, author: str, text: str) -> str:
        if target_id not in self.evidence and target_id not in self.findings and target_id not in self.unknowns:
            raise KeyError(f"Unknown target ID: {target_id}")
        existing = [
            annotation_id
            for annotations in self.annotations.values()
            for annotation_id in []
        ]
        del existing
        annotation_id = f"ANNO-{sum(len(items) for items in self.annotations.values()) + 1:06d}"
        payload = {
            "annotation_id": annotation_id,
            "target_id": target_id,
            "author": author,
            "text": text,
            "created_at": utc_now(),
            "schema_version": "v5/annotation/1",
        }
        self._append_event("AnnotationAdded", target_id, payload)
        self.record_event("AnnotationCreated", target_id, {"annotation_id": annotation_id})
        return annotation_id

    def get_annotations(self, target_id: str) -> list[dict[str, Any]]:
        return [deepcopy(annotation) for annotation in self.annotations.get(target_id, [])]

    def add_unknown(self, question: str) -> str:
        unknown_id = self._next_id("UN", self.unknowns)
        payload = {
            "unknown_id": unknown_id,
            "question": question,
            "status": "UNKNOWN",
            "created_at": utc_now(),
            "schema_version": "v5/unknown/1",
        }
        self._append_event("UnknownCreated", unknown_id, payload)
        self.record_event("UnknownIngested", unknown_id)
        return unknown_id

    def resolve_unknown(self, unknown_id: str, evidence_id: str) -> dict[str, Any]:
        if unknown_id not in self.unknowns:
            raise KeyError(f"Unknown unknown ID: {unknown_id}")
        if evidence_id not in self.evidence:
            raise KeyError(f"Unknown evidence ID: {evidence_id}")
        payload = {"unknown_id": unknown_id, "evidence_id": evidence_id}
        event = self._append_event("UnknownResolved", unknown_id, payload)
        self.record_event("UNKNOWN_RESOLVED_EVENT", unknown_id, {"evidence_id": evidence_id})
        return event

    def list_unknowns(self) -> list[dict[str, Any]]:
        return [deepcopy(record) for record in self.unknowns.values()]

    def add_relationship(
        self,
        source_id: str,
        target_id: str,
        relationship: str,
    ) -> dict[str, Any]:
        known_ids = set(self.evidence) | set(self.findings) | set(self.unknowns)
        missing = [item for item in (source_id, target_id) if item not in known_ids]
        if missing:
            raise KeyError(f"Unknown relationship record IDs: {', '.join(missing)}")
        payload = {
            "source_id": source_id,
            "target_id": target_id,
            "relationship": relationship,
            "created_at": utc_now(),
            "schema_version": "v5/relationship/1",
        }
        event = self._append_event("RelationshipCreated", source_id, payload)
        self.record_event("RelationshipCreated", target_id, payload)
        return event

    def get_related(self, record_id: str) -> list[dict[str, Any]]:
        return [
            deepcopy(item)
            for item in self.relationships
            if item["source_id"] == record_id or item["target_id"] == record_id
        ]

    def find_findings(self, classification: str) -> list[dict[str, Any]]:
        classification = classification.upper()
        return [
            deepcopy(record)
            for record in self.findings.values()
            if record["classification"] == classification
        ]

    def record_event(
        self,
        event_type: str,
        record_id: str,
        payload: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        return self._append_event(event_type, record_id, payload or {})

    def query_events(self, record_id: str) -> list[dict[str, Any]]:
        return [deepcopy(event) for event in self.audit.get(record_id, [])]

    def get_provenance(self, record_id: str) -> dict[str, Any]:
        if record_id in self.findings:
            finding = self.findings[record_id]
            evidence = [
                self.get_evidence(evidence_id)
                for evidence_id in finding["evidence_ids"]
            ]
            return {
                "finding": deepcopy(finding),
                "evidence": evidence,
                "sources": [
                    {
                        "source_url": item["source_url"],
                        "source_type": item["source_type"],
                        "collected_at": item["collected_at"],
                        "collector": item["collector"],
                    }
                    for item in evidence
                ],
            }
        if record_id in self.evidence:
            return {"evidence": self.get_evidence(record_id)}
        if record_id in self.unknowns:
            return {"unknown": deepcopy(self.unknowns[record_id])}
        raise KeyError(f"Unknown record ID: {record_id}")

    def retire_record(self, record_id: str, reason: str) -> dict[str, Any]:
        known_ids = set(self.evidence) | set(self.findings) | set(self.unknowns) | set(self.annotations)
        if record_id not in known_ids:
            raise KeyError(f"Unknown record ID: {record_id}")
        payload = {
            "record_id": record_id,
            "reason": reason,
            "retired_at": utc_now(),
            "schema_version": "v5/retirement/1",
        }
        return self._append_event("RecordRetired", record_id, payload)
