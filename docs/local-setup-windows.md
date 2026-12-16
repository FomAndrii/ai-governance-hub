# Local setup on Windows (no Docker required)

This guide runs the first AI Systems Register locally with SQLite. SQLite is included with Python; it does not require installing or starting a database server.

## 1. Open the project

1. Extract the project ZIP to a folder such as `C:\Projects\ai_governance_hub`.
2. Open that folder in VS Code (`File` → `Open Folder`).
3. Open the VS Code terminal (`Terminal` → `New Terminal`). Make sure the terminal is in the project root: the folder should contain `app`, `frontend`, `requirements.txt` and `README.md`.

## 2. Create the Python environment

Run these commands one at a time in PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If PowerShell blocks environment activation, run this command in that terminal and then activate again:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

The `(.venv)` prefix should appear in the terminal after activation.

## 3. Set the local database

Create your local environment file:

```powershell
Copy-Item .env.example .env
```

The `.env` file must contain:

```text
APP_NAME=AI Governance Hub
DATABASE_URL=sqlite:///./ai_governance_hub.db
APP_ENV=development
```

If you already have a `.env` from an earlier PostgreSQL version, edit its `DATABASE_URL` line to the SQLite value above.

## 4. Start the API (Terminal 1)

```powershell
uvicorn app.main:app --reload
```

Leave this terminal running. Visit `http://127.0.0.1:8000/health`. You should see a small JSON response with `"status": "ok"`. The SQLite file `ai_governance_hub.db` is created automatically in the project folder.

You can also open `http://127.0.0.1:8000/docs` to see the API endpoints.

## 5. Start the register screen (Terminal 2)

In VS Code, open a second terminal (`Terminal` → `New Terminal`). Activate the same environment and run Streamlit:

```powershell
.\.venv\Scripts\Activate.ps1
streamlit run frontend/streamlit_app.py
```

Your browser should open the AI Systems Register. Create a demo organization first, then register an AI system such as ChatGPT Enterprise.

## 6. Stop the applications

Press `Ctrl+C` in each terminal. The SQLite database file remains in the project folder, so your test records will still be present the next time you start the application.

## Common problems

- **`uvicorn` is not recognized:** check that `.venv` is activated, then run `python -m pip install -r requirements.txt`. You can also start the API with `python -m uvicorn app.main:app --reload`.
- **`streamlit` is not recognized:** check that `.venv` is activated and install the requirements. You can start it with `python -m streamlit run frontend/streamlit_app.py`.
- **Streamlit says the backend is unavailable:** make sure the API terminal is still running at `http://127.0.0.1:8000`.
- **`no such table` error:** stop the API, verify that `.env` uses the SQLite URL above, and start the API again. The development app creates its tables on startup.
- **Port already in use:** close the previous process or start Uvicorn on another port and update the FastAPI address in the Streamlit sidebar.

## Important limitation

This is a local learning prototype. It does not yet include login, access control or isolation between organizations. Use fictional data only. Do not expose it to the internet or enter real personal, client or confidential information.
