"""Append-only annotations interface."""

from .api import Repository


class AnnotationStore:
    def __init__(self, repository: Repository) -> None:
        self.repository = repository

    def add(self, target_id: str, author: str, text: str) -> str:
        return self.repository.add_annotation(target_id, author, text)

    def get(self, target_id: str) -> list[dict]:
        return self.repository.get_annotations(target_id)
