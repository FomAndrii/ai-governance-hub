"""Load the checked-in regulatory catalogue into the reference tables.

Run only after the application database has been created. Re-running is safe:
rows are merged by stable source/requirement/control IDs.
"""
import json
from datetime import date
from pathlib import Path

from app.db.session import SessionLocal
from app.models.regulatory import (
    RegulatorySource, RegulatoryRequirement, Control, RequirementControlMapping
)

DATASET = Path(__file__).resolve().parents[1] / "app" / "data" / "regulatory_dataset.json"

def main() -> None:
    payload = json.loads(DATASET.read_text(encoding="utf-8"))
    db = SessionLocal()
    try:
        for row in payload["sources"]:
            db.merge(RegulatorySource(
                source_id=row["source_id"], framework=row["framework"],
                title=row["title"], version=row["version"], url=row["url"],
                legal_force=row["legal_force"], reviewed_on=date.fromisoformat(row["reviewed_on"]),
                notes=row.get("notes")
            ))
        for row in payload["requirements"]:
            db.merge(RegulatoryRequirement(
                requirement_id=row["requirement_id"], source_id=row["source_id"],
                framework=row["framework"], citation=row["citation"], title=row["title"],
                obligation_summary=row["obligation_summary"], applies_to_roles=row["applies_to_roles"],
                applicability_conditions=row["applicability_conditions"],
                effective_from=date.fromisoformat(row["effective_from"]),
                effective_date_notes=row.get("effective_date_notes", ""),
                applicability_mode=row["applicability_mode"], priority=row["priority"],
                implementation_caveat=row["implementation_caveat"],
                source_url=row["source_url"], last_reviewed=date.fromisoformat(row["last_reviewed"]),
                enabled=True
            ))
        for row in payload["controls"]:
            db.merge(Control(
                control_id=row["control_id"], title=row["title"], objective=row["objective"],
                control_type=row["control_type"], priority=row["priority"],
                suggested_owner_role=row["suggested_owner_role"],
                illustrative_evidence=row["illustrative_evidence"]
            ))
        for row in payload["requirement_control_mappings"]:
            db.merge(RequirementControlMapping(**row))
        db.commit()
        print(f"Seeded {len(payload['sources'])} sources, {len(payload['requirements'])} requirements, "
              f"{len(payload['controls'])} controls and {len(payload['requirement_control_mappings'])} mappings.")
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()

if __name__ == "__main__":
    main()
