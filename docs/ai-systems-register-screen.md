# AI Systems Register screen — v0.2.0

## Purpose

The screen provides a simple interface for the first product module: recording and viewing the AI applications an organization uses.

## Technology choice

- Streamlit: first user interface, chosen to keep the learning curve and implementation scope small.
- FastAPI: API used by the UI.
- SQLite: local development storage (no Docker required). PostgreSQL is the planned database for a later stage.
- The Streamlit screen calls FastAPI over HTTP. It does not query PostgreSQL directly.

## Current capabilities

1. Checks whether the FastAPI backend is reachable.
2. Lists organizations and allows a first organization to be created if none exists.
3. Allows the user to select an organization.
4. Registers an AI system with its name, provider, department, purpose, type, organization role, lifecycle status and preliminary personal-data indicator.
5. Displays total, active, proposed and pilot system counts.
6. Searches by system, provider, department or purpose.
7. Filters by department and lifecycle status.
8. Displays details for a selected record.

## Run locally (Windows PowerShell)

Terminal 1, from the project root:

```powershell
.\.venv\Scripts\Activate.ps1
uvicorn app.main:app --reload
```

Terminal 2, from the same project root:

```powershell
.\.venv\Scripts\Activate.ps1
streamlit run frontend/streamlit_app.py
```

The API must be running before the Streamlit screen is opened.

## Important limitations

- This is a local prototype, not a production application.
- Authentication and authorization are not implemented.
- Organization isolation is not secure yet; the organization selector is not an access-control mechanism.
- Edit/delete operations are not implemented.
- The personal-data field is a self-reported inventory value, not a GDPR assessment.
- Registering a system does not authorize its use or establish compliance.
- The UI currently supports one system record per submission; vendor names are resolved by the API.
- Do not enter real personal, confidential or commercially sensitive information.

## Next learning objective

Walk through one complete request: Streamlit form → FastAPI endpoint → Pydantic validation → SQLAlchemy model → SQLite → API response → refreshed register.
