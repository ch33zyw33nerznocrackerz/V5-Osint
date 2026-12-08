"""Event-sourced evidence-first repository implementation."""

from .api import Repository
from .evidence_store import EvidenceStore
from .findings_store import FindingsStore
from .annotations import AnnotationStore

__version__ = "v5"

__all__ = ["Repository", "EvidenceStore", "FindingsStore", "AnnotationStore", "__version__"]
