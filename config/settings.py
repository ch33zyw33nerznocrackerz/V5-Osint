"""Centralized configuration for the v5 evidence-first platform."""

from dataclasses import dataclass
from os import getenv


@dataclass(frozen=True)
class Settings:
    lm_studio_endpoint: str = getenv(
        "V5_LM_STUDIO_ENDPOINT",
        "http://127.0.0.1:8080",
    )
    model_name: str = getenv("V5_MODEL_NAME", "")
    lm_studio_timeout_seconds: float = 300.0
    fetch_timeout_seconds: float = 30.0
    fetch_limit_bytes: int = 10 * 1024 * 1024
    cache_enabled: bool = True
    audit_enabled: bool = True
    repository_dir: str = getenv("V5_REPOSITORY_DIR", "storage")
    repository_version: str = "v5"


settings = Settings()
