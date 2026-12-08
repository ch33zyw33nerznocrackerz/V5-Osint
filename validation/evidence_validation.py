"""Record integrity and linkage checks.

These checks do not validate or invalidate evidence as truth. They only verify
that preserved repository records are complete, internally linked, hashed,
and schema-compatible.
"""

from __future__ import annotations

from repository.api import Repository


class EvidenceValidation:
    """Preservation and citation integrity checks, never truth judgments."""
    def __init__(self, repository: Repository) -> None:
        self.repository = repository

    def validate_evidence(self, evidence_id: str) -> dict:
        if evidence_id not in self.repository.evidence:
            return {"evidence_id": evidence_id, "valid": False, "errors": ["Evidence does not exist"]}

        errors: list[str] = []
        record = self.repository.get_evidence(evidence_id)
        if not record["source_url"]:
            errors.append("Source URL missing")
        if not record["source_type"]:
            errors.append("Source type missing")
        if not record["collector"]:
            errors.append("Collector missing")
        if not record["collected_at"]:
            errors.append("Collection timestamp missing")
        if not record["hash"]:
            errors.append("Hash missing")
        if not self.repository.verify_evidence(evidence_id):
            errors.append("SHA-256 hash mismatch")
        if record["schema_version"] != "v5/evidence/1":
            errors.append("Unsupported evidence schema")

        return {
            "evidence_id": evidence_id,
            "valid": not errors,
            "errors": errors,
        }

    def validate_finding(self, finding_id: str) -> dict:
        if finding_id not in self.repository.findings:
            return {"finding_id": finding_id, "valid": False, "errors": ["Finding does not exist"]}

        errors: list[str] = []
        finding = self.repository.get_finding(finding_id)
        if not finding["claim"]:
            errors.append("Claim missing")
        if not finding["evidence_ids"]:
            errors.append("No evidence citations")
        for evidence_id in finding["evidence_ids"]:
            if evidence_id not in self.repository.evidence:
                errors.append(f"Cited evidence does not exist: {evidence_id}")
        if finding["schema_version"] != "v5/finding/1":
            errors.append("Unsupported finding schema")

        return {
            "finding_id": finding_id,
            "valid": not errors,
            "errors": errors,
        }
