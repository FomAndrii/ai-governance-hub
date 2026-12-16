import uuid
from datetime import date, datetime
from pydantic import BaseModel, ConfigDict, Field


class AssessmentCreate(BaseModel):
    # Optional overrides if the user answers extra screening questions at assessment time
    intended_purpose: str | None = None
    personal_data_involved: str | None = None
    special_category_data_involved: str | None = None
    affects_individuals: str | None = None
    external_interaction: str | None = None
    extra_answers: dict = Field(default_factory=dict)


class AssessmentFindingRead(BaseModel):
    id: uuid.UUID
    requirement_id: str | None = None
    finding_code: str
    applicability_result: str
    rationale: str
    human_review_required: bool
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)


class AssessmentRead(BaseModel):
    id: uuid.UUID
    organization_id: uuid.UUID
    ai_system_id: uuid.UUID
    assessment_type: str
    status: str
    questionnaire_version: str
    ruleset_version: str
    regulatory_dataset_version: str
    legal_snapshot_date: date
    answers: dict
    outcome: str | None
    created_at: datetime
    findings: list[AssessmentFindingRead] = []
    model_config = ConfigDict(from_attributes=True)