from __future__ import annotations

from collections import deque
from html.parser import HTMLParser
from urllib.parse import urljoin, urlparse
import urllib.request

from collector.fetcher import PageFetcher


class LinkExtractor(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = set()

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            for key, value in attrs:
                if key == "href" and value:
                    self.links.add(value)


class DomainCrawler:
    def __init__(self, page_fetcher: PageFetcher):
        self.page_fetcher = page_fetcher

    def crawl(self, start_url: str, max_pages: int = 100):
        domain = urlparse(start_url).netloc

        visited = set()
        queue = deque([start_url])

        while queue and len(visited) < max_pages:
            url = queue.popleft()

            if url in visited:
                continue

            try:
                evidence_id, text = self.page_fetcher.fetch(url)

                print(f"[+] Collected {url}")
                visited.add(url)

                req = urllib.request.Request(
                    url,
                    headers={"User-Agent": "v5-crawler/1.0"}
                )

                with urllib.request.urlopen(req, timeout=20) as response:
                    html_doc = response.read().decode(
                        "utf-8",
                        errors="replace"
                    )

                parser = LinkExtractor()
                parser.feed(html_doc)

                for link in parser.links:
                    absolute = urljoin(url, link)

                    if urlparse(absolute).netloc == domain:
                        if absolute not in visited:
                            queue.append(absolute)

            except Exception as exc:
                print(f"[-] {url}: {exc}")

        return visited