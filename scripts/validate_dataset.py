import json
from pathlib import Path

p = Path(__file__).resolve().parents[1] / "app" / "data" / "regulatory_dataset.json"
data = json.loads(p.read_text(encoding="utf-8"))
req_ids = {x["requirement_id"] for x in data["requirements"]}
control_ids = {x["control_id"] for x in data["controls"]}
assert len(req_ids) == len(data["requirements"]), "Duplicate requirement IDs"
assert len(control_ids) == len(data["controls"]), "Duplicate control IDs"
for item in data["requirements"]:
    for cid in item["control_ids"]:
        assert cid in control_ids, f"Unknown control {cid} in {item['requirement_id']}"
for item in data["requirement_control_mappings"]:
    assert item["requirement_id"] in req_ids
    assert item["control_id"] in control_ids
print(f"OK: {len(req_ids)} requirements, {len(control_ids)} controls, {len(data['requirement_control_mappings'])} mappings")
