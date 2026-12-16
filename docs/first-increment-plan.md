# Increment 1 — what to learn and implement

1. Run the API and inspect `/docs`. Understand dependency injection (`get_db`) and why the route does not create its own database connection.
2. Inspect `Organization` and `AISystem`. Trace how a Pydantic request becomes a SQLAlchemy row and then a response schema.
3. Create an organization, then register one AI system using Swagger UI.
4. Inspect the SQLite tables and compare the logical model with `sql/schema.sql` (the PostgreSQL reference schema).
5. Run `python scripts/validate_dataset.py` and inspect the CSV/JSON.
6. Run `pytest`.

Before real pilot use, add Alembic, authentication, organization membership, role-based access, tenant isolation and audit logging.
