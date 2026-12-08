"""Findings-specific permanent store interface."""

from .api import Repository


class FindingsStore:
    def __init__(self, repository: Repository) -> None:
        self.repository = repository

    def add(self, claim: str, evidence_ids: list[str]) -> str:
        return self.repository.add_finding(claim, evidence_ids)

    def get(self, finding_id: str) -> dict:
        return self.repository.get_finding(finding_id)

    def classify(self, finding_id: str, classification: str, analyst: str | None = None) -> dict:
        return self.repository.add_classification(finding_id, classification, analyst)
