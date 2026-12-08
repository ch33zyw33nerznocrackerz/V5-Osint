# V5-Osint
evidence first data collector
# V5 Evidence-First Research Platform
 what would you say is enough for A.I.to be considered safe to use in complex investigations?               ## Overview

V5 is an evidence-first investigative research platform designed around immutable records, provenance tracking, append-only analysis, auditability, reproducibility, and explicit handling of unknowns.

The platform treats evidence as the authoritative source of truth. Analysis, classifications, reports, and AI-generated outputs are derivative artifacts that must remain linked to preserved evidence.



---

## Core Principles

### Evidence Is Authoritative

All findings, conclusions, analytical products, network diagrams, timelines, and reports must trace back to preserved evidence.

```text
Evidence → Finding → Analysis
```

Evidence is the foundation.

Analysis is derivative.

---

### AI Is Not Evidence

AI can assist with analysis and correlation, but AI-generated content is never evidence.

```text
Evidence remains authoritative.
AI analysis remains subordinate.
```

---

### Immutability

Evidence records cannot be:

- Edited
- Rewritten
- Replaced
- Deleted
- Summarized in-place

New information creates new records.

History is preserved.

---

### Append-Only Architecture

The platform is designed around event sourcing and append-only records.

Examples:

- EvidenceCreated
- FindingCreated
- AnnotationAdded
- FindingClassified
- UnknownResolved
- RecordRetired

Nothing is rewritten.

---

### Unknowns Are First-Class Records

An unanswered question is not the same thing as a negative result.

Example:

```json
{
  "question": "Current employer",
  "status": "UNKNOWN"
}
```

Unknowns remain visible until evidence resolves them.

---

## Project Status

This repository contains a recovered implementation of the 5 version architecture including:

- Versioned schemas
- Evidence repository
- Findings repository
- Deterministic entity extraction from evidence
- Annotation system
- Unknown registry
- Classification history
- Validation framework
- Collection framework
- Reporting components
- LM Studio integration
- Timeline construction
- Relationship and network analysis
- Event-based storage

The repository is currently undergoing preservation, documentation, verification, and modernization.

---

## Repository Structure

```text
v5-evidence-first/

docs/
    Discovery and historical documentation

src/

    analysis/
        Entity extraction
        Correlation
        Timeline construction
        Network analysis
        Analytical products

    collector/
        Fetch and collection components

    repository/
        Evidence, findings, annotations,
        relationships, provenance

    schema/
        Versioned record definitions

    validation/
        Integrity and provenance validation

    reporting/
        Report generation

    search/
        Search provider abstraction

    storage/
        Event storage

tests/
    Verification and regression tests
```

---

## Architectural Flow

```text
Search
    ↓
Collection
    ↓
Evidence Repository
    ↓
Entity Extraction
    ↓
Findings
    ↓
Correlation
    ↓
Timeline and Network
    ↓
Analytical Products
    ↓
Reporting
```

Entity extraction uses deterministic patterns for emails, URLs, domains, and phone
numbers, then creates findings linked to the source evidence. Correlation and
analysis consume those findings.

The repository continues to treat preserved evidence as authoritative.

---

## Record Types

### Evidence

Preserved artifacts collected from external sources.

Examples:

- Web pages
- Documents
- Metadata
- Public records
- Search results

---

### Findings

Claims or observations linked to supporting evidence.

Examples:

```text
SUPPORTED
UNSUPPORTED
UNVERIFIED
CONTRADICTED
CORROBORATED
INCONCLUSIVE
SUPERSEDED
HISTORICAL
```

---

### Annotations

Append-only observations, notes, reviews, disagreements, and analyses.

---

### Unknowns

Questions awaiting evidentiary resolution.

---

### Relationships

Connections between records, entities, evidence items, and findings.

---

### Audit Events

Immutable records describing repository activity.

---

## Design Goals

The system is designed to support:

- Reproducible research
- Evidence preservation
- Chain of custody
- Source provenance
- Historical reconstruction
- Transparent analytical workflows
- Auditability
- Offline operation
- Local-first analysis

---

## Success Criteria

A V5 implementation is successful when:

- Evidence cannot be modified.
- Findings remain traceable.
- Unknowns remain visible.
- Contradictions remain visible.
- Analysis never replaces evidence.
- Every finding can be traced to its sources.
- Every action is auditable.
- Repository history can be reconstructed from events.

---

## Design Maxim

```text
Evidence is preserved.
Findings are preserved.
Annotations accumulate.
Classifications evolve.
History remains visible.
Nothing is rewritten.
```

---

## Recovery Notes


The current effort focuses on:

1. Preservation of historical design work.
2. Verification of surviving implementation.
3. Documentation of original architecture.
4. Comparison with successor projects.
5. Identification of reusable concepts and components.

Before major refactoring or modernization, the recovered system should be documented and archived in its original form.
