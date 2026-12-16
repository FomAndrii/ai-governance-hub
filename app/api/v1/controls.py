import uuid
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.core import AISystem, Assessment, ControlAssignment
from app.models.regulatory import Control, RegulatoryRequirement, RequirementControlMapping
from app.schemas.control_assignment import (
    ControlAssignmentCreate,
    ControlAssignmentRead,
    ControlAssignmentUpdate,
    ControlRead,
    DraftDocumentRequest,
    DraftDocumentResponse,
    DraftPlanRequest,
    DraftPlanResponse,
    RecommendedControlRead,
)
from app.services.llm_advisor import (
    generate_control_action_plan,
    generate_governance_document,
)

router = APIRouter(tags=["Governance management"])

STARTER_CONTROLS = [
    {
        "control_id": "CTRL-AI-POLICY",
        "title": "Approved AI Usage Policy",
        "objective": "Establish clear internal rules on approved AI tools, permitted data inputs, and prohibited uses.",
        "control_type": "organizational",
        "priority": "P1",
        "suggested_owner_role": "Management / Compliance Lead",
        "illustrative_evidence": ["Signed AI Acceptable Use Policy", "Staff acknowledgment log"],
    },
    {
        "control_id": "CTRL-AI-LITERACY",
        "title": "Employee AI Literacy Training (AI Act Art. 4)",
        "objective": "Ensure staff using AI systems have sufficient AI literacy regarding capabilities, limitations, and risks.",
        "control_type": "training",
        "priority": "P1",
        "suggested_owner_role": "HR / Department Lead",
        "illustrative_evidence": ["Training slides or syllabus", "Attendance and completion records"],
    },
    {
        "control_id": "CTRL-VENDOR-DPA",
        "title": "Vendor DPA & Data Security Review (GDPR Art. 28)",
        "objective": "Verify the provider's Data Processing Agreement, data residency, retention settings, and training opt-out.",
        "control_type": "legal_privacy",
        "priority": "P1",
        "suggested_owner_role": "DPO / Legal",
        "illustrative_evidence": ["Executed DPA", "Vendor security and zero-data-retention confirmation"],
    },
    {
        "control_id": "CTRL-HUMAN-REVIEW",
        "title": "Human Review of External Outputs",
        "objective": "Require qualified human review before AI-generated content or outputs are shared with clients or the public.",
        "control_type": "operational",
        "priority": "P2",
        "suggested_owner_role": "Department Manager",
        "illustrative_evidence": ["Editorial sign-off checklist", "Sample reviewed outputs"],
    },
    {
        "control_id": "CTRL-TRANSPARENCY",
        "title": "AI Interaction & Content Transparency Notice (AI Act Art. 50)",
        "objective": "Inform users when they interact with an AI system or view synthetic AI-generated content where required.",
        "control_type": "transparency",
        "priority": "P2",
        "suggested_owner_role": "Product / Marketing Owner",
        "illustrative_evidence": ["Screenshot of user-facing disclosure notice"],
    },
]


def ensure_starter_controls(db: Session) -> None:
    if db.query(Control).count() == 0:
        for item in STARTER_CONTROLS:
            db.add(Control(**item))
        db.commit()


@router.get("/controls", response_model=list[ControlRead])
def list_controls(db: Session = Depends(get_db)):
    ensure_starter_controls(db)
    return db.query(Control).order_by(Control.priority.asc(), Control.title.asc()).all()


@router.get(
    "/ai-systems/{system_id}/recommended-controls",
    response_model=list[RecommendedControlRead],
)
def get_recommended_controls(system_id: uuid.UUID, db: Session = Depends(get_db)):
    if not db.get(AISystem, system_id):
        raise HTTPException(status_code=404, detail="AI system not found")

    latest_assessment = (
        db.query(Assessment)
        .filter(Assessment.ai_system_id == system_id)
        .order_by(Assessment.created_at.desc())
        .first()
    )
    if not latest_assessment or not latest_assessment.findings:
        return []

    req_ids = sorted(
        {f.requirement_id for f in latest_assessment.findings if f.requirement_id}
    )
    if not req_ids:
        return []

    mappings = (
        db.query(RequirementControlMapping)
        .filter(RequirementControlMapping.requirement_id.in_(req_ids))
        .all()
    )
    reqs_by_id = {
        r.requirement_id: r
        for r in db.query(RegulatoryRequirement)
        .filter(RegulatoryRequirement.requirement_id.in_(req_ids))
        .all()
    }

    triggers_by_control: dict[str, list[str]] = {}
    for m in mappings:
        req = reqs_by_id.get(m.requirement_id)
        label = f"{req.citation}: {req.title}" if req else m.requirement_id
        triggers_by_control.setdefault(m.control_id, [])
        if label not in triggers_by_control[m.control_id]:
            triggers_by_control[m.control_id].append(label)

    if not triggers_by_control:
        return []

    controls = (
        db.query(Control)
        .filter(Control.control_id.in_(list(triggers_by_control.keys())))
        .order_by(Control.priority.asc(), Control.title.asc())
        .all()
    )

    results = []
    for ctrl in controls:
        item = RecommendedControlRead.model_validate(ctrl)
        item.triggered_by = triggers_by_control.get(ctrl.control_id, [])
        results.append(item)
    return results


@router.get("/ai-systems/{system_id}/controls", response_model=list[ControlAssignmentRead])
def list_system_controls(system_id: uuid.UUID, db: Session = Depends(get_db)):
    if not db.get(AISystem, system_id):
        raise HTTPException(status_code=404, detail="AI system not found")
    return (
        db.query(ControlAssignment)
        .filter(ControlAssignment.ai_system_id == system_id)
        .order_by(ControlAssignment.created_at.asc())
        .all()
    )


@router.post("/ai-systems/{system_id}/controls", response_model=ControlAssignmentRead, status_code=201)
def assign_system_control(
    system_id: uuid.UUID,
    payload: ControlAssignmentCreate,
    db: Session = Depends(get_db),
):
    system = db.get(AISystem, system_id)
    if not system:
        raise HTTPException(status_code=404, detail="AI system not found")

    ensure_starter_controls(db)
    control = db.get(Control, payload.control_id)
    if not control:
        raise HTTPException(status_code=404, detail="Control not found")

    existing = (
        db.query(ControlAssignment)
        .filter(
            ControlAssignment.ai_system_id == system_id,
            ControlAssignment.control_id == payload.control_id,
        )
        .first()
    )
    if existing:
        raise HTTPException(status_code=409, detail="This control is already assigned to this AI system.")

    assignment = ControlAssignment(
        organization_id=system.organization_id,
        ai_system_id=system.id,
        control_id=control.control_id,
        owner_name=payload.owner_name.strip() if payload.owner_name and payload.owner_name.strip() else None,
        status=payload.status,
        due_date=payload.due_date,
        implementation_note=(
            payload.implementation_note.strip()
            if payload.implementation_note and payload.implementation_note.strip()
            else None
        ),
    )
    db.add(assignment)
    db.commit()
    db.refresh(assignment)
    return assignment


@router.patch(
    "/ai-systems/{system_id}/controls/{assignment_id}",
    response_model=ControlAssignmentRead,
)
def update_system_control(
    system_id: uuid.UUID,
    assignment_id: uuid.UUID,
    payload: ControlAssignmentUpdate,
    db: Session = Depends(get_db),
):
    assignment = db.get(ControlAssignment, assignment_id)
    if not assignment or assignment.ai_system_id != system_id:
        raise HTTPException(status_code=404, detail="Control assignment not found")

    update_data = payload.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        if isinstance(value, str):
            value = value.strip() or None
        setattr(assignment, field, value)

    db.commit()
    db.refresh(assignment)
    return assignment

@router.post(
    "/ai-systems/{system_id}/controls/{assignment_id}/draft-plan",
    response_model=DraftPlanResponse,
)
def draft_control_action_plan(
    system_id: uuid.UUID,
    assignment_id: uuid.UUID,
    payload: DraftPlanRequest,
    db: Session = Depends(get_db),
):
    system = db.get(AISystem, system_id)
    if not system:
        raise HTTPException(status_code=404, detail="AI system not found")

    assignment = db.get(ControlAssignment, assignment_id)
    if not assignment or assignment.ai_system_id != system_id:
        raise HTTPException(status_code=404, detail="Control assignment not found")

    latest_assessment = (
        db.query(Assessment)
        .filter(Assessment.ai_system_id == system_id)
        .order_by(Assessment.created_at.desc())
        .first()
    )
    findings_summary = []
    if latest_assessment and latest_assessment.findings:
        findings_summary = [
            f"{f.finding_code}: {f.rationale}" for f in latest_assessment.findings
        ]

    context = {
        "organization_name": system.organization.name if system.organization else "Organization",
        "country_code": system.organization.country_code if system.organization else "BE",
        "system_name": system.name,
        "vendor_name": system.vendor_name,
        "department": system.department,
        "provider_role": system.provider_role,
        "lifecycle_status": system.lifecycle_status,
        "intended_purpose": system.intended_purpose,
        "personal_data_involved": system.personal_data_involved,
        "special_category_data_involved": system.special_category_data_involved,
        "affects_individuals": system.affects_individuals,
        "external_interaction": system.external_interaction,
        "findings": findings_summary,
        "control_title": assignment.control_title,
        "control_objective": assignment.control_objective,
        "owner_name": assignment.owner_name,
        "suggested_owner_role": (
            assignment.control.suggested_owner_role if assignment.control else "Owner"
        ),
        "illustrative_evidence": (
            assignment.control.illustrative_evidence if assignment.control else []
        ),
    }

    try:
        return generate_control_action_plan(payload.provider, context)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc


@router.post(
    "/ai-systems/{system_id}/draft-document",
    response_model=DraftDocumentResponse,
)
def draft_system_governance_document(
    system_id: uuid.UUID,
    payload: DraftDocumentRequest,
    db: Session = Depends(get_db),
):
    system = db.get(AISystem, system_id)
    if not system:
        raise HTTPException(status_code=404, detail="AI system not found")

    latest_assessment = (
        db.query(Assessment)
        .filter(Assessment.ai_system_id == system_id)
        .order_by(Assessment.created_at.desc())
        .first()
    )
    findings_summary = (
        [f"{f.finding_code}: {f.rationale}" for f in latest_assessment.findings]
        if latest_assessment and latest_assessment.findings
        else []
    )

    assignments = (
        db.query(ControlAssignment)
        .filter(ControlAssignment.ai_system_id == system_id)
        .all()
    )
    controls_summary = [
        f"[{a.priority}] {a.control_title} (Status: {a.status}, Owner: {a.owner_name or 'Unassigned'})"
        for a in assignments
    ]

    context = {
        "organization_name": system.organization.name if system.organization else "Organization",
        "country_code": system.organization.country_code if system.organization else "BE",
        "system_name": system.name,
        "vendor_name": system.vendor_name,
        "department": system.department,
        "provider_role": system.provider_role,
        "lifecycle_status": system.lifecycle_status,
        "intended_purpose": system.intended_purpose,
        "personal_data_involved": system.personal_data_involved,
        "special_category_data_involved": system.special_category_data_involved,
        "affects_individuals": system.affects_individuals,
        "external_interaction": system.external_interaction,
        "findings": findings_summary,
        "assigned_controls": controls_summary,
    }

    try:
        return generate_governance_document(
            payload.provider,
            context,
            payload.document_type,
            payload.custom_instructions,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc