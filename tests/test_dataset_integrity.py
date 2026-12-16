import json
from pathlib import Path

DATASET = Path(__file__).resolve().parents[1] / "app" / "data" / "regulatory_dataset.json"

def test_all_requirement_control_links_resolve():
    data = json.loads(DATASET.read_text(encoding="utf-8"))
    requirements = {x["requirement_id"] for x in data["requirements"]}
    controls = {x["control_id"] for x in data["controls"]}
    assert len(requirements) == len(data["requirements"])
    assert len(controls) == len(data["controls"])
    for req in data["requirements"]:
        assert set(req["control_ids"]).issubset(controls)
    for mapping in data["requirement_control_mappings"]:
        assert mapping["requirement_id"] in requirements
        assert mapping["control_id"] in controls
