"""Page fetcher that preserves raw evidence before parsing or analysis."""

from __future__ import annotations

import base64
import hashlib
import html
import urllib.request
from html.parser import HTMLParser
from typing import Any

from config.settings import settings
from repository.api import Repository


class _TextExtractor(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self._parts: list[str] = []

    def handle_data(self, data: str) -> None:
        if data.strip():
            self._parts.append(html.unescape(data))

    def text(self) -> str:
        return "\n".join(self._parts)


class PageFetcher:
    def __init__(
        self,
        repository: Repository,
        collector: str = "page_fetcher",
    ) -> None:
        self.repository = repository
        self.collector = collector

    def fetch(
        self,
        url: str,
        source_type: str = "web_page",
    ) -> tuple[str, str]:
        request = urllib.request.Request(
            url,
            headers={
                "Accept": "text/html,application/xhtml+xml",
                "User-Agent": "v5-evidence-collector/1",
            },
        )

        with urllib.request.urlopen(
            request,
            timeout=settings.fetch_timeout_seconds,
        ) as response:
            raw_bytes = response.read(
                settings.fetch_limit_bytes + 1
            )

            if len(raw_bytes) > settings.fetch_limit_bytes:
                raise ValueError(
                    "Fetched page exceeds configured fetch limit"
                )

            final_url = response.geturl()
            content_type = response.headers.get(
                "Content-Type",
                "",
            )

        raw_html = raw_bytes.decode(
            "utf-8",
            errors="replace",
        )

        extractor = _TextExtractor()
        extractor.feed(raw_html)

        metadata: dict[str, Any] = {
            "final_url": final_url,
            "content_type": content_type,
            "raw_size_bytes": len(raw_bytes),
            "raw_sha256": hashlib.sha256(
                raw_bytes
            ).hexdigest(),
            "raw_base64": base64.b64encode(
                raw_bytes
            ).decode("ascii"),
        }

        evidence_id = self.repository.add_evidence(
            content=raw_html,
            source_url=final_url,
            source_type=source_type,
            collector=self.collector,
            metadata=metadata,
        )

        self.repository.record_event(
            "PAGE_FETCHED",
            evidence_id,
            {
                "requested_url": url,
                "final_url": final_url,
            },
        )

        return evidence_id, extractor.text()