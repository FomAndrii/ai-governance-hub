# Architecture decisions — v0.1.0

## ADR-001: Separate requirements, controls and mappings

A legal requirement is not the same object as an operational control. A requirement may be supported by multiple controls and one control may support several requirements. The many-to-many mapping therefore has its own table. This avoids implying that a mapped control is universally mandatory in every fact pattern.

## ADR-002: Keep applicability conditions explicit

Store `applies_to_roles`, `applicability_conditions`, `effective_from`, `applicability_mode` and caveats on each requirement. A future rules engine will evaluate facts against these conditions; it must not reduce the legal analysis to a single risk label.

## ADR-003: Use stable string IDs for requirements and controls

IDs such as `AIA-ART4-001` and `CTL-AIA-LIT-001` remain stable when descriptions are revised. The dataset itself has a version and an `as_of_date`. Production should add validity windows and a change log.

## ADR-004: UUIDs for organization-owned records

Organizations, AI systems, users and similar business entities use UUID primary keys. Regulatory requirements and controls use stable human-readable IDs because they are reference catalogue records.

## ADR-005: JSONB only for flexible attributes

Core relationships remain relational. JSONB is used for questionnaire responses, conditions and extensible metadata, not to replace foreign keys or join tables.

## ADR-006: Assessment reproducibility

An assessment must retain its input answers, questionnaire version, ruleset version, regulatory dataset version/as-of date, generated findings, reviewer and decision. Never overwrite a previous assessment run.

## ADR-007: Multi-tenancy before real customer data

The first code slice does not yet implement authentication or tenant isolation. Before a pilot, add authenticated users, organization membership, authorization checks on every query, database constraints and preferably PostgreSQL Row-Level Security. Test cross-tenant access explicitly.

## ADR-008: Deterministic screening before LLM assistance

The first screening logic is simple and transparent. LLMs may later help extract facts from vendor documents, but should not independently make legal classifications. Store extracted facts and sources; run reviewed deterministic rules; require human review for ambiguous/high-impact cases.

## ADR-009: SQLite for the first local learning increment

Use SQLite for the first local run so a learner can run the API and register screen without installing Docker or a database server. Keep SQLAlchemy types portable; use PostgreSQL JSONB as a dialect-specific variant. Move to PostgreSQL before a multi-user pilot or production deployment.
