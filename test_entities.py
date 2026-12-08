import tempfile
import unittest
from pathlib import Path

from analysis.entities import extract_findings
from repository import Repository


class EntityFindingTest(unittest.TestCase):
    def setUp(self):
        self.tempdir = tempfile.TemporaryDirectory()
        self.repository = Repository(Path(self.tempdir.name))

    def tearDown(self):
        self.tempdir.cleanup()

    def add_evidence(self, content: str) -> str:
        return self.repository.add_evidence(
            content=content,
            source_url="https://source.example/record",
            source_type="web_page",
            collector="test",
        )

    def claims(self) -> list[str]:
        return [finding["claim"] for finding in self.repository.findings.values()]

    def test_email_in_evidence_creates_finding(self):
        evidence_id = self.add_evidence("Contact the researcher at contact@example.com.")

        created = extract_findings(self.repository)

        self.assertEqual(len(created), 1)
        self.assertIn("Email discovered: contact@example.com", self.claims())
        event_types = [event["event"] for event in self.repository.events]
        self.assertIn("FindingCreated", event_types)
        self.assertIn("FindingIngested", event_types)
        self.assertTrue(
            any(
                event["event"] == "EvidenceLinked"
                and event["payload"]["target_id"] == evidence_id
                for event in self.repository.events
            )
        )

    def test_url_in_evidence_creates_finding(self):
        self.add_evidence("More information: https://example.org/reports/1.")

        extract_findings(self.repository)

        self.assertIn(
            "URL discovered: https://example.org/reports/1",
            self.claims(),
        )

    def test_multiple_entities_create_multiple_findings(self):
        evidence_id = self.add_evidence(
            "Contact contact@example.com; visit https://records.example.org/item, "
            "see archive.example.net or call +1 (212) 555-0199."
        )

        extract_findings(self.repository)

        self.assertIn("Email discovered: contact@example.com", self.claims())
        self.assertIn(
            "URL discovered: https://records.example.org/item",
            self.claims(),
        )
        self.assertIn("Domain discovered: archive.example.net", self.claims())
        self.assertIn("Phone number discovered: +1 (212) 555-0199", self.claims())
        self.assertTrue(
            all(
                finding["evidence_ids"] == [evidence_id]
                for finding in self.repository.findings.values()
            )
        )

    def test_duplicate_entities_do_not_create_duplicate_findings(self):
        self.add_evidence(
            "Contact contact@example.com and CONTACT@example.com; "
            "again contact@example.com."
        )
        self.add_evidence("Another record lists contact@example.com.")

        first_run = extract_findings(self.repository)
        second_run = extract_findings(self.repository)

        self.assertEqual(len(first_run), 2)
        self.assertEqual(second_run, [])
        self.assertEqual(
            self.claims().count("Email discovered: contact@example.com"),
            2,
        )


if __name__ == "__main__":
    unittest.main()
