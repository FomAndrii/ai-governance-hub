from app.services.screening import evaluate_simple_screening

def test_recruitment_purpose_triggers_review():
    result = evaluate_simple_screening({"intended_purpose":"CV screening and recruitment", "personal_data_involved":"yes"})
    flags = {x["flag"] for x in result["findings"]}
    assert "POTENTIAL_ANNEX_III_EMPLOYMENT" in flags
    assert result["outcome"] == "REVIEW_REQUIRED"

def test_no_flag_is_not_compliance_claim():
    result = evaluate_simple_screening({"intended_purpose":"internal brainstorming", "personal_data_involved":"no"})
    assert result["outcome"] == "NO_FLAG_FROM_LIMITED_RULES"
    assert result["limitations"]
