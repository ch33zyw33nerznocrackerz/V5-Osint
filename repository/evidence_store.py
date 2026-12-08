"""Evidence-specific store interface."""

from .api import Repository


class EvidenceStore:
    def __init__(self, repository: Repository) -> None:
        self.repository = repository

    def add(self, content: str, source_url: str, source_type: str, collector: str) -> str:
        return self.repository.add_evidence(content, source_url, source_type, collector)

    def get(self, evidence_id: str) -> dict:
        return self.repository.get_evidence(evidence_id)

    def verify(self, evidence_id: str) -> bool:
        return self.repository.verify_evidence(evidence_id)
