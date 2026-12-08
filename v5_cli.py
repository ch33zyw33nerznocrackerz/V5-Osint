"""Small v5 operational entry point."""

from __future__ import annotations

import argparse

from config.settings import settings
from reporting.report import evidence_report
from repository.api import Repository
from validation.evidence_validation import                EvidenceValidation                                                        


def main() -> int:
    

    parser = argparse.ArgumentParser(
        description="Evidence-first v5 repository"
    )

    parser.add_argument("--crawl")
    parser.add_argument("--max-pages", type=int, default=100)
    parser.add_argument("--storage", default=settings.repository_dir)
    parser.add_argument("--report", action="store_true")
    parser.add_argument("--verify-all", action="store_true")
    parser.add_argument("--timeline", action="store_true")
    parser.add_argument("--network", action="store_true")

    args = parser.parse_args()

    repository = Repository(args.storage)
    validator = EvidenceValidation(repository)

    if args.crawl:
        from collector.fetcher import PageFetcher
        from collector.crawler import DomainCrawler

        crawler = DomainCrawler(PageFetcher(repository))

        crawler.crawl(
            args.crawl,
            max_pages=args.max_pages,
        )

    if args.verify_all:
        evidence_results = [
            validator.validate_evidence(evidence_id)
            for evidence_id in repository.evidence
        ]

        finding_results = [
            validator.validate_finding(finding_id)
            for finding_id in repository.findings
        ]

        print(
            {
                "event_log_valid": repository.verify_event_log(),
                "evidence": evidence_results,
                "findings": finding_results,
            }
        )

    if args.report:
 
        print(evidence_report(repository))

    if args.timeline:
        from analysis.timeline import build_timeline

        print(build_timeline(repository))

    if args.network:
        from analysis.network import build_network

        print(build_network(repository))

    return 0



if __name__ == "__main__":
    raise SystemExit(main())