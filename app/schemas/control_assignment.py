import uuid
from datetime import date, datetime
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, field_validator

class ControlRead(BaseModel):
    control_id: str
    title: str
    objective: str
    control_type: str
    priority: str
    suggested_owner_role: str
    illustrative_evidence: list[str] = []
    model_config = ConfigDict(from_attributes=True)

    @field_validator("illustrative_evidence", mode="before")
    @classmethod
    def coerce_evidence_to_list(cls, value):
        if value is None:
            return []
        if isinstance(value, str):
            cleaned = value.strip().strip("[]")
            return [item.strip() for item in cleaned.split(",") if item.strip()] if cleaned else []
        return value


class ControlAssignmentCreate(BaseModel):
    control_id: str = Field(min_length=2, max_length=100)
    owner_name: str | None = Field(default=None, max_length=150)
    status: str = "not_started"
    due_date: date | None = None
    implementation_note: str | None = None


class ControlAssignmentUpdate(BaseModel):
    owner_name: str | None = Field(default=None, max_length=150)
    status: str | None = None
    due_date: date | None = None
    implementation_note: str | None = None


class ControlAssignmentRead(BaseModel):
    id: uuid.UUID
    organization_id: uuid.UUID
    ai_system_id: uuid.UUID
    control_id: str
    control_title: str
    control_objective: str
    priority: str
    owner_name: str | None
    status: str
    due_date: date | None
    implementation_note: str | None
    created_at: datetime
    updated_at: datetime
    model_config = ConfigDict(from_attributes=True)


class DraftPlanRequest(BaseModel):
    provider: Literal["openai", "gemini"] = "openai"


class DraftPlanResponse(BaseModel):
    provider: str
    model: str
    draft_plan: str


class RecommendedControlRead(ControlRead):
    triggered_by: list[str] = []


class DraftDocumentRequest(BaseModel):
    provider: Literal["openai", "gemini"] = "gemini"
    document_type: Literal[
        "ai_usage_policy",
        "transparency_notice",
        "role_scope_memo",
        "ai_literacy_plan",
        "custom",
    ] = "ai_usage_policy"
    custom_instructions: str | None = Field(default=None, max_length=1000)


class DraftDocumentResponse(BaseModel):
    provider: str
    model: str
    document_type: str
    draft_document: str