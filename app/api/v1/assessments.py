import uuid
from datetime import date
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.core import AISystem, Assessment, AssessmentFinding
from app.schemas.assessment import AssessmentCreate, AssessmentRead
from app.services.screening import evaluate_simple_screening
from app.models.regulatory import RegulatoryRequirement

router = APIRouter(prefix="/ai-systems/{system_id}/assessments", tags=["Risk assessment"])


@router.post("", response_model=AssessmentRead, status_code=201)
def run_ai_system_assessment(
    system_id: uuid.UUID,
    payload: AssessmentCreate | None = None,
    db: Session = Depends(get_db),
):
    system = db.get(AISystem, system_id)
    if not system:
        raise HTTPException(status_code=404, detail="AI system not found")

    payload = payload or AssessmentCreate()

    # Combine the system's stored inventory attributes with any overrides sent in the request
    answers = {
        "intended_purpose": payload.intended_purpose or system.intended_purpose,
        "personal_data_involved": payload.personal_data_involved or system.personal_data_involved,
        "special_category_data_involved": (
            payload.special_category_data_involved or system.special_category_data_involved
        ),
        "affects_individuals": payload.affects_individuals or system.affects_individuals,
        "external_interaction": payload.external_interaction or system.external_interaction,
        "provider_role": system.provider_role,
        "system_type": system.system_type,
        **payload.extra_answers,
    }

    screening_result = evaluate_simple_screening(answers)

    assessment = Assessment(
        organization_id=system.organization_id,
        ai_system_id=system.id,
        assessment_type="preliminary",
        status="completed",
        questionnaire_version="v0.1",
        ruleset_version=screening_result["ruleset_version"],
        regulatory_dataset_version=screening_result["dataset_as_of"],
        legal_snapshot_date=date.fromisoformat(screening_result["dataset_as_of"]),
        answers=answers,
        outcome=screening_result["outcome"],
    )

    valid_req_ids = {
        row[0] for row in db.query(RegulatoryRequirement.requirement_id).all()
    }

    all_req_ids = {
        req_id
        for item in screening_result["findings"]
        for req_id in (item.get("requirement_ids") or [])
    }
    reqs_by_id = (
        {
            r.requirement_id: r
            for r in db.query(RegulatoryRequirement)
            .filter(RegulatoryRequirement.requirement_id.in_(all_req_ids))
            .all()
        }
        if all_req_ids
        else {}
    )

    for item in screening_result["findings"]:
        req_ids = item.get("requirement_ids") or [None]
        for req_id in req_ids:
            req = reqs_by_id.get(req_id) if req_id else None
            prefix = f"[{req.citation} — {req.title}] " if req else ""
            rationale = (
                f"{prefix}{item['reason']} "
                f"Recommended next step: {item['next_step']} "
                f"({item['legal_reference']})"
            )
            assessment.findings.append(
                AssessmentFinding(
                    requirement_id=req_id,
                    finding_code=item["flag"],
                    applicability_result="review_required",
                    rationale=rationale,
                    human_review_required=True,
                )
            )

    db.add(assessment)
    db.commit()
    db.refresh(assessment)
    return assessment


@router.get("", response_model=list[AssessmentRead])
def list_ai_system_assessments(
    system_id: uuid.UUID,
    db: Session = Depends(get_db),
):
    system = db.get(AISystem, system_id)
    if not system:
        raise HTTPException(status_code=404, detail="AI system not found")

    return (
        db.query(Assessment)
        .filter(Assessment.ai_system_id == system_id)
        .order_by(Assessment.created_at.desc())
        .all()
    )