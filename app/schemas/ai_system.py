import uuid
from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field

class OrganizationCreate(BaseModel):
    name: str = Field(min_length=2, max_length=200)
    country_code: str = Field(default="BE", min_length=2, max_length=2)

class OrganizationRead(OrganizationCreate):
    id: uuid.UUID
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)

class AISystemCreate(BaseModel):
    organization_id: uuid.UUID
    name: str = Field(min_length=2, max_length=200)
    intended_purpose: str = Field(min_length=10)
    description: str | None = None
    department: str | None = None
    system_type: str = "unknown"
    provider_role: str = "unknown"
    lifecycle_status: str = "proposed"
    vendor_id: uuid.UUID | None = None
    vendor_name: str | None = Field(default=None, max_length=200)
    personal_data_involved: str = "unknown"
    special_category_data_involved: str = "unknown"
    affects_individuals: str = "unknown"
    external_interaction: str = "unknown"
    metadata: dict = Field(default_factory=dict)

class AISystemUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=200)
    intended_purpose: str | None = Field(default=None, min_length=10)
    description: str | None = None
    department: str | None = None
    system_type: str | None = None
    provider_role: str | None = None
    lifecycle_status: str | None = None
    vendor_id: uuid.UUID | None = None
    vendor_name: str | None = Field(default=None, max_length=200)
    personal_data_involved: str | None = None
    special_category_data_involved: str | None = None
    affects_individuals: str | None = None
    external_interaction: str | None = None
    metadata: dict | None = None

class AISystemRead(BaseModel):
    id: uuid.UUID
    organization_id: uuid.UUID
    vendor_id: uuid.UUID | None
    vendor_name: str | None = None
    name: str
    intended_purpose: str
    description: str | None
    department: str | None
    system_type: str
    provider_role: str
    lifecycle_status: str
    personal_data_involved: str
    special_category_data_involved: str
    affects_individuals: str
    external_interaction: str
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)
