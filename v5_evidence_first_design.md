# V5 Evidence-First Research Platform - Design Handoff

**Repository version: v5**

## Project Intent

Design an evidence-first investigative research platform centered on immutable evidence preservation, chain of custody, provenance tracking, append-only analysis, auditability, reproducibility, explicit unknowns, and complete findings history.

The system is not an AI content-generation platform. AI is a tool for analysis, and AI-generated content is never evidence. Evidence remains authoritative.

## Core Philosophy

**Nothing can be changed.** Stored records are append-only and immutable. There is no update, replacement, rewrite, in-place edit, or hard-delete operation for evidence or derived records. Classification, resolution, annotation, and retirement are expressed as new events; prior events remain unchanged.

## What Evidence Means

Evidence is a preserved, collected artifact: HTML, text, public-record content, metadata, timestamps, source information, or another collected object. It is evidence because it was collected and preserved, not because the system has judged it true, reliable, relevant, useful, or decisive.

The repository does not validate or invalidate evidence. It does not decide:

- that a claim is true or false
- that a source is trustworthy or untrustworthy
- that a statement is authentic or forged
- that an artifact is significant or insignificant
- that collected information proves or disproves a finding

The repository may verify that a record has not changed since collection. It may verify provenance fields, schema shape, citations, links, and cryptographic hashes. These are integrity and traceability checks, not determinations of evidential truth or reliability.

```text
Collected artifact
    -> preserved evidence
    -> integrity and provenance checks
    -> analytical support assessment
    -> finding classification
```

### Classification Boundary

`SUPPORTED`, `UNSUPPORTED`, `CONTRADICTED`, `CORROBORATED`, `UNVERIFIED`, `INCONCLUSIVE`, `SUPERSEDED`, and `HISTORICAL` classify findings or analytical interpretations. They must never be used to label an evidence artifact as valid or invalid.

A contradictory source is still evidence. An unsupported finding remains preserved. An unverified record remains evidence.

### Evidence Is Authoritative

All findings, conclusions, profiles, assessments, relationship maps, timelines, and risk assessments must trace to preserved evidence.

```text
Evidence -> Finding -> Analysis
```

Evidence is the foundation. Analysis is derivative.

### Evidence Is Immutable

Once evidence enters the repository it cannot be:

- edited
- rewritten
- summarized in-place
- replaced
- altered by later findings

New information creates new records. History is never rewritten.

### Annotation Is Append-Only

Observations, analyses, classifications, counterarguments, disagreements, correlations, and risk assessments accumulate without altering existing records.

```text
Evidence
  |- Annotation A
  |- Annotation B
  +- Annotation C
```

### Unknowns Are First-Class Records

Unknown does not mean false or not found. It remains explicitly visible until resolved through evidence.

```json
{
  "question": "Current employer",
  "status": "UNKNOWN"
}
```

### Findings Are Preserved

Findings are never deleted because they are unsupported, contradicted, obsolete, unpopular, or insignificant.

Possible classifications:

- `SUPPORTED`
- `UNSUPPORTED`
- `CONTRADICTED`
- `CORROBORATED`
- `UNVERIFIED`
- `INCONCLUSIVE`
- `SUPERSEDED`
- `HISTORICAL`

Classification changes create history. The finding remains.

### Facts Are Preserved Regardless of Significance

The repository does not determine importance or truthfulness of interpretation. It preserves positive, negative, neutral, interesting, and mundane facts. Importance is classification; preservation is mandatory.

### Facts Are Neutral

The repository stores what was observed, where it came from, when it was collected, and how it was collected. Interpretation remains separate from evidence.

### Repository Preserves History, Not Consensus

Conflicting interpretations remain. Disagreement becomes part of the record.

## V5 Implementation Roadmap

### Phase 0 - Stabilization

Create a centralized `config/settings.py`, verify LM Studio reachability and model availability before startup, define versioned schemas, and run syntax compilation before execution.

### Phase 1 - Evidence Repository

Create `repository/evidence_store.py` with immutable evidence records, SHA-256 hashes, source provenance, duplicate detection, and unknown records.

### Phase 2 - Collection Layer

Add a standardized search adapter and page fetcher. Collected HTML, parsed text, metadata, timestamps, and source information enter the evidence repository before any summarization or analysis.

### Phase 3 - Findings Repository

Create `repository/findings_store.py`. Findings receive permanent IDs and classification history. Status changes never overwrite prior states.

### Phase 4 - Annotation Framework

Create append-only annotations and anonymous analyst IDs. Annotations support observations, analyses, correlations, risk notes, disagreements, and reviews.

### Phase 5 - Validation Engine

Verify source provenance fields, citations, evidence existence, SHA-256 integrity, schemas, and relationship completeness. This is not evidence validation or invalidation. It never labels collected artifacts as true or false. Finding support and contradictions remain separate analytical classifications.

### Phase 6 - Analysis Engine

Build evidence correlation, chronological timelines, entity and reference matching, network graphs, and pattern analysis. Every analytical product links to supporting evidence.

### Phase 7 - Reporting Layer

Reports include every claim, classification, supporting evidence, citation, known unknown, active contradiction, and provenance trace.

### Phase 8 - Audit and Chain of Custody

Record search, fetch, ingest, classification, annotation, review, report, and retirement events. Support audit timelines and periodic hash, schema, and link verification.

### Phase 9 - Advanced Investigative Modules

Only after previous phases are stable:

- OSINT research and archive analysis
- Financial ownership and relationship analysis
- Graph and association analysis
- Evidence-based risk assessment
- Behavioral observation and trend analysis

Advanced analysis remains analytical product data, never evidence.

## Repository API Design

### Design Principles

- append-only
- immutable evidence
- permanent findings
- versioned schemas
- full provenance
- no hard delete

### Record Types

- `Evidence`
- `Finding`
- `Annotation`
- `Unknown`
- `Relationship`
- `AuditEvent`
- `ClassificationEvent`

### Repository Layout

```text
repository/
  api.py
  evidence.py
  findings.py
  annotations.py
  unknowns.py
  relationships.py
  audit.py
  schemas/
  storage/
```

### Evidence API

```python
repository.add_evidence(
    content=html_text,
    source_url=url,
    source_type="web_page",
    collector="collector_agent",
)
repository.get_evidence(evidence_id)
repository.verify_evidence(evidence_id)
repository.search_evidence(text="treasurer")
```

### Findings API

```python
repository.add_finding(
    claim="Subject listed as treasurer",
    evidence_ids=["EV-000014"],
)
repository.get_finding(finding_id)
repository.classify_finding(
    finding_id=finding_id,
    classification="SUPPORTED",
)
repository.get_finding_history(finding_id)
```

### Annotation API

```python
repository.add_annotation(
    target_id="FD-000055",
    author="AN-031",
    text="Supported by county filing.",
)
repository.get_annotations(target_id)
```

### Unknown API

```python
repository.add_unknown(question="Current employer")
repository.resolve_unknown(
    unknown_id="UN-000033",
    evidence_id="EV-000551",
)
repository.list_unknowns()
```

### Relationship API

```python
repository.add_relationship(
    source_id="EV-000011",
    target_id="EV-000777",
    relationship="REFERENCES",
)
repository.get_related("EV-000011")
```

### Classification API

```python
repository.add_classification(
    target_id="FD-000055",
    classification="SUPPORTED",
    analyst="AN-031",
)
repository.get_classification_history("FD-000055")
```

### Audit API

```python
repository.record_event(
    event_type="PAGE_FETCHED",
    record_id="EV-000014",
)
repository.query_events(record_id="EV-000014")
```

### Provenance API

```python
repository.get_provenance("FD-000055")
```

The preferred result is a trace:

```text
Finding -> Evidence -> Source
```

### Reporting Queries

```python
repository.find_findings(classification="SUPPORTED")
repository.find_findings(classification="CONTRADICTED")
repository.list_unknowns()
```

### Retirement API

There is no hard-delete API. Retirement creates an immutable retirement event:

```python
repository.retire_record(record_id="EV-000014", reason="Superseded by authenticated copy")
```

The underlying record remains retrievable and auditable.

## Preferred Storage Model

Use an event-sourced repository. Events are the source of truth:

- `EvidenceCreated`
- `EvidenceVerified`
- `EvidenceLinked`
- `FindingCreated`
- `FindingClassified`
- `AnnotationAdded`
- `UnknownCreated`
- `UnknownResolved`
- `RelationshipCreated`
- `ClassificationAdded`
- `RecordRetired`
- `AuditEventCreated`

Current state is reconstructed from events. Nothing is overwritten and nothing is deleted.

## Record Examples

### Evidence

```json
{
  "evidence_id": "EV-000001",
  "content": "...",
  "source_url": "...",
  "source_type": "web_page",
  "collected_at": "...",
  "collector": "collector_agent",
  "hash": "...",
  "schema_version": "v5/evidence/1"
}
```

### Finding

```json
{
  "finding_id": "FD-000001",
  "claim": "...",
  "evidence_ids": ["EV-000001"],
  "classification": "UNVERIFIED"
}
```

### Annotation

```json
{
  "annotation_id": "ANNO-000001",
  "target_id": "FD-000001",
  "author": "AN-001",
  "text": "..."
}
```

### Unknown

```json
{
  "unknown_id": "UN-000001",
  "question": "Current employer",
  "status": "UNKNOWN"
}
```

### Relationship

```json
{
  "source_id": "EV-000011",
  "target_id": "EV-000777",
  "relationship": "REFERENCES"
}
```

## Decision Log

| ID | Decision | Rationale | Status |
| --- | --- | --- | --- |
| D-001 | Evidence is the system of record | Prevents AI output and later interpretations from replacing collected evidence | Accepted |
| D-002 | Evidence is immutable | Preserves exact collected content and enables integrity verification | Accepted |
| D-003 | Findings are permanent | Unsupported or obsolete findings retain historical value and provenance | Accepted |
| D-004 | Classifications are events | A single mutable classification field would erase review history | Accepted |
| D-005 | Annotations are append-only | Analysis can accumulate without rewriting observations or prior conclusions | Accepted |
| D-006 | Unknowns are permanent records | An unanswered question is distinct from a negative or unsupported finding | Accepted |
| D-007 | The repository performs no significance, truth, morality, or risk judgment | Interpretation and judgment belong to higher analytical layers | Accepted |
| D-008 | The event log is the source of truth | Reconstruction provides complete history and makes hard deletion unnecessary | Accepted |
| D-009 | Retirement does not delete records | Retirement is a provenance event and the original content remains auditable | Accepted |
| D-010 | AI analysis cannot become evidence | AI output must remain linked to evidence and clearly identified as derived analysis | Accepted |

## Handoff Checklist

- [ ] Confirm Python runtime and repository conventions.
- [ ] Add the `repository/api.py` implementation to the target application.
- [ ] Replace JSONL development storage with the selected durable storage implementation.
- [ ] Define formal JSON schemas for every `Evidence`, `Finding`, `Annotation`, `Unknown`, `Relationship`, `AuditEvent`, and `ClassificationEvent` record.
- [ ] Add validation for required provenance fields.
- [ ] Implement atomic event append and crash-safe replay.
- [ ] Add immutable evidence content protection at storage level.
- [ ] Add automated SHA-256 verification.
- [ ] Add duplicate evidence detection.
- [ ] Add finding-evidence integrity checks.
- [ ] Add classification vocabulary validation.
- [ ] Add audit records to every public repository operation.
- [ ] Add provenance traversal for findings and annotations.
- [ ] Add reporting for unknowns, contradictions, and classifications.
- [ ] Add collection-layer tests before enabling live collection.
- [ ] Implement LM Studio model preflight and syntax validation.
- [ ] Verify no public or internal delete method exists.
- [ ] Run an end-to-end evidence -> finding -> annotation -> classification -> audit scenario.
- [ ] Back up the event log and document recovery procedures.

## Implementation Status

Implemented in the v5 workspace:

- centralized configuration
- LM Studio model preflight
- versioned v5 record schemas
- append-only JSONL event storage
- SHA-256 evidence integrity
- event-chain integrity
- evidence and finding APIs
- append-only annotation API
- unknown registry and resolution
- relationships
- classification history
- retirement events
- evidence/page collection
- evidence validation
- evidence-linked reporting
- LM Studio analysis adapter
- shared-source correlation
- v5 command-line verification/report entry point
- `task.txt` live-execution configuration

Verification records are implemented as append-only analytical events:

- immutable verification ID and timestamp
- target record linkage
- supporting and contradicting evidence IDs
- unknown dependencies
- verification status and confidence
- anonymous analyst identity
- optional parent verification

Target manifests and collection events are implemented as append-only records:

- target manifest ID, submission timestamp, administrator, and target list
- search and fetch event IDs
- query, result count, timestamp, collector, and evidence links

Search query records are implemented as append-only records:

- query ID
- manifest and target linkage
- exact query text
- collector identity
- execution timestamp

Evidence links are implemented as append-only relationship records:

- link ID and timestamp
- search query linkage
- collection event linkage
- evidence artifact linkage

Advanced projections implemented:

- chronological timeline construction
- evidence/finding network graph projection
- evidence-linked risk, behavioral, financial, and OSINT analytical products
- reports include timeline and network context

Live collection and AI execution remain inactive until the administrator supplies explicit targets in `task.txt` or an approved target source file.

## Success Criteria

A v5 system is complete when:

- Evidence cannot be modified.
- Findings cannot be deleted due to perceived insignificance.
- Every finding traces to evidence.
- Every evidence item traces to provenance.
- Unknowns remain visible.
- Contradictions remain visible.
- Annotations are append-only.
- Classifications evolve without rewriting history.
- Every action is reconstructable through audit records.
- AI analysis remains subordinate to preserved evidence.

## Design Maxim

```text
Evidence is preserved.
Findings are preserved.
Annotations accumulate.
Classifications evolve.
History remains visible.
Nothing is rewritten.
```
