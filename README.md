# AI Governance Hub (MVP v1.0.0)

An end-to-end AI governance and regulatory compliance platform designed for European and Belgian organizations. Built with **FastAPI**, **PostgreSQL** (with SQLite support for zero-Docker local runs), **Streamlit**, and an **AI Governance Copilot** (Google Gemini and OpenAI), it guides teams from AI system discovery through preliminary regulatory screening, mapped control execution, and policy drafting.

## Important Legal & Scope Disclaimer

This software is an engineering MVP and decision-support tool. It does **not** constitute formal legal advice, an exhaustive regulatory audit, certification, or a guarantee of compliance.

- **Regulatory Snapshot:** **14 December 2026** (Ruleset `catalog-0.3.0`, Dataset `0.2.0`), incorporating **Regulation (EU) 2024/1689 (EU AI Act)** as amended by **Regulation (EU) 2026/1744 (Digital Omnibus on AI, effective 2 December 2026)**, **Regulation (EU) 2016/679 (GDPR)**, and **ISO/IEC 42001**.
- **Human-in-the-Loop Requirement:** Screening flags, control recommendations, and AI-generated document drafts are working baselines that must be reviewed and approved by qualified legal, privacy (DPO), and governance personnel based on the organization's exact facts and sector.

## Core MVP Capabilities

1. **AI Systems Register**
   - Multi-organization support with country context (defaulting to Belgium `BE`).
   - Full CRUD inventory tracking system name, vendor, department, AI system type, lifecycle status (`proposed`, `pilot`, `active`, `suspended`, `retired`), operator role (`deployer`, `provider`, `both`, `unknown`), intended purpose, and data/interaction flags.
   - Live metrics, search, and department/status filtering.

2. **Deterministic Preliminary Regulatory Screening (`catalog-0.3.0`)**
   - Evaluates registered AI systems against versioned, reproducible triage rules linked directly to the seeded regulatory catalogue:
     - **EU AI Act Prohibited Practices (Article 5):** Flags emotion recognition in the workplace or educational institutions (Art. 5(1)(f)), non-consensual intimate imagery / CSAM generation (Art. 5(1)(ba)–(bb), effective 2 December 2026), and other Art. 5 indicators.
     - **EU AI Act Horizontal & High-Risk Triage:** Evaluates operator role/scope (Art. 2, 3, 25), horizontal AI literacy obligations (Art. 4), and Annex III employment use cases (Art. 6(2)–(3)).
     - **EU AI Act Transparency & Synthetic Media (Article 50 & Article 111(4)):** Flags external natural-person interaction (Art. 50(1)), emotion recognition disclosure (Art. 50(3)), deepfake/public-interest text disclosure (Art. 50(4)), and machine-readable synthetic content marking (Art. 50(2)) following the 2 December 2026 expiration of the Art. 111(4) transitional period.
     - **GDPR Triage:** Evaluates personal data processing principles, lawful basis, processor agreements, security safeguards, and special-category data (GDPR Articles 5, 6, 9, 28, and 32).
   - Stores timestamped assessment history with statutory citations and human-review flags.

3. **Mapped Governance Controls & Action Plan**
   - **Seeded Reference Knowledge Graph:** 3 regulatory frameworks, 34 regulatory requirements, 41 operational controls, and 63 requirement-to-control mappings.
   - Automatically surfaces **Recommended Controls** triggered by the system's latest screening findings.
   - Assigns controls to owners with due dates, statuses (`not_started`, `in_progress`, `completed`, `not_applicable`), progress metrics, and implementation notes.
   - **AI Copilot Action Plan Generator:** Drafts concrete, system-specific implementation steps using Google Gemini or OpenAI ChatGPT.

4. **Governance Document Drafter**
   - Generates editable Markdown working drafts grounded in the organization's profile, AI system attributes, screening findings, and assigned controls:
     - Internal AI Acceptable Use Policy
     - External AI Transparency Notice (EU AI Act Art. 50)
     - EU AI Act Scope & Operator Role Memo (Art. 2, 3, 25)
     - Role-Based AI Literacy Programme Plan (EU AI Act Art. 4)
     - Custom Governance Document
   - Supports in-browser editing and one-click `.md` download.

## Architecture & Data Separation

- **Regulatory Requirements (`regulatory_requirements`):** Legal or voluntary framework obligations, statutory citations, applicability conditions, and effective dates.
- **Governance Controls (`controls`):** Concrete organizational and technical measures an organization implements to manage risk.
- **Requirement-Control Mappings (`requirement_control_mappings`):** Many-to-many crosswalks linking legal obligations to supporting operational controls.
- **Assessments & Findings (`assessments`, `assessment_findings`):** Immutable screening snapshots bound to a ruleset version and legal snapshot date for auditability.

## Quick Start (Windows PowerShell)

Requires **Python 3.11+**. Works with **PostgreSQL** or local **SQLite** (no Docker required for local evaluation).

### 1. Configure Environment & Dependencies

```powershell
Copy-Item .env.example .env
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 2. Seed the Regulatory & Control Reference Dataset

Run the idempotent seed script once on a new database to load the 3 sources, 34 requirements, 41 controls, and 63 mappings:

```powershell
python -m scripts.seed_reference_data
```

### 3. Start the FastAPI Backend (Terminal 1)

```powershell
uvicorn app.main:app --reload
```

- Interactive Swagger API docs: `[http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)`
- Health check: `[http://127.0.0.1:8000/health](http://127.0.0.1:8000/health)`

### 4. Start the Streamlit Application (Terminal 2)

Open a second terminal in the repository root, activate `.venv`, and launch the UI:

```powershell
.\.venv\Scripts\Activate.ps1
streamlit run frontend/streamlit_app.py
```

Open `http://localhost:8501` in your browser.

### 5. Run Automated Tests (Optional)

```powershell
pytest
```

## API Reference

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/health` | Service health check |
| `POST` | `/api/v1/organizations` | Create an organization |
| `GET` | `/api/v1/organizations` | List organizations |
| `POST` | `/api/v1/ai-systems` | Register an AI system (auto-resolves vendors) |
| `GET` | `/api/v1/ai-systems` | List AI systems (filterable by `organization_id`) |
| `GET` | `/api/v1/ai-systems/{system_id}` | Retrieve an AI system record |
| `PATCH` | `/api/v1/ai-systems/{system_id}` | Update AI system attributes |
| `POST` | `/api/v1/ai-systems/{system_id}/assessments` | Run and persist preliminary regulatory screening |
| `GET` | `/api/v1/ai-systems/{system_id}/assessments` | List screening history and findings |
| `GET` | `/api/v1/controls` | List full governance control catalogue |
| `GET` | `/api/v1/ai-systems/{system_id}/recommended-controls` | Retrieve controls mapped to latest screening findings |
| `GET` | `/api/v1/ai-systems/{system_id}/controls` | List controls assigned to an AI system |
| `POST` | `/api/v1/ai-systems/{system_id}/controls` | Assign a control to an AI system |
| `PATCH` | `/api/v1/ai-systems/{system_id}/controls/{assignment_id}` | Update control owner, status, due date, or notes |
| `POST` | `/api/v1/ai-systems/{system_id}/controls/{assignment_id}/draft-plan` | Generate AI-tailored control implementation steps |
| `POST` | `/api/v1/ai-systems/{system_id}/draft-document` | Generate a working governance document draft |

## Project Structure

```text
frontend/
  streamlit_app.py           Streamlit UI (Register, Screening, Controls, Document Drafter)
app/
  api/v1/                    FastAPI routers (organizations, ai_systems, assessments, controls)
  core/                      Application configuration and environment settings
  db/                        SQLAlchemy engine, session management, and base metadata
  models/                    ORM models (organizations, systems, assessments, regulatory, controls)
  schemas/                   Pydantic request/response validation schemas
  services/                  Deterministic screening engine and LLM Copilot service
  data/                      Versioned regulatory & control JSON dataset (v0.2.0)
scripts/
  seed_reference_data.py     Idempotent loader for regulatory sources, requirements, controls, and mappings
sql/                         PostgreSQL reference schema DDL
tests/                       Automated unit and API tests
```

## Production Roadmap (Post-MVP)

1. **Authentication & Multi-Tenant Isolation:** Add JWT/OAuth2 authentication, role-based access control (Admin, Legal/DPO, System Owner), and row-level tenant enforcement.
2. **Database Migrations:** Replace startup `create_all()` with versioned **Alembic** migrations.
3. **Structured Evidence Repository & Audit Export:** Attach verifiable evidence artifacts (links, review sign-offs, audit timestamps) to each control and export consolidated compliance reports (PDF/DOCX).
4. **Organization-Wide Executive Dashboard:** Portfolio-level risk heatmap, overdue P1 control alerts, and AI literacy completion tracking across all registered systems.