import uuid
from datetime import date, datetime
from sqlalchemy import String, Text, Date, DateTime, Boolean, ForeignKey, func, Uuid, JSON
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.base import Base
from app.models.regulatory import Control

JSON_TYPE = JSON().with_variant(JSONB(), "postgresql")


class Organization(Base):
    __tablename__ = "organizations"
    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    country_code: Mapped[str] = mapped_column(String(2), default="BE", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    ai_systems: Mapped[list["AISystem"]] = relationship(back_populates="organization")

class Vendor(Base):
    __tablename__ = "vendors"
    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(200), nullable=False, unique=True)
    website: Mapped[str | None] = mapped_column(String(500))
    notes: Mapped[str | None] = mapped_column(Text)

class AISystem(Base):
    __tablename__ = "ai_systems"
    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    organization_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False, index=True)
    vendor_id: Mapped[uuid.UUID | None] = mapped_column(Uuid(as_uuid=True), ForeignKey("vendors.id", ondelete="SET NULL"))
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    intended_purpose: Mapped[str] = mapped_column(Text, nullable=False)
    department: Mapped[str | None] = mapped_column(String(120))
    system_type: Mapped[str] = mapped_column(String(80), default="unknown", nullable=False)
    provider_role: Mapped[str] = mapped_column(String(80), default="unknown", nullable=False)
    lifecycle_status: Mapped[str] = mapped_column(String(40), default="proposed", nullable=False)
    personal_data_involved: Mapped[str] = mapped_column(String(20), default="unknown", nullable=False)
    special_category_data_involved: Mapped[str] = mapped_column(String(20), default="unknown", nullable=False)
    affects_individuals: Mapped[str] = mapped_column(String(20), default="unknown", nullable=False)
    external_interaction: Mapped[str] = mapped_column(String(30), default="unknown", nullable=False)
    metadata_json: Mapped[dict] = mapped_column("metadata", JSON_TYPE, default=dict, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    organization: Mapped[Organization] = relationship(back_populates="ai_systems")
    vendor: Mapped[Vendor | None] = relationship()

    @property
    def vendor_name(self) -> str | None:
        """Return the related vendor name for API responses."""
        return self.vendor.name if self.vendor else None

class Assessment(Base):
    __tablename__ = "assessments"
    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    organization_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False
    )
    ai_system_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("ai_systems.id", ondelete="CASCADE"), nullable=False, index=True
    )
    assessment_type: Mapped[str] = mapped_column(String(60), default="preliminary", nullable=False)
    status: Mapped[str] = mapped_column(String(40), default="completed", nullable=False)
    questionnaire_version: Mapped[str] = mapped_column(String(40), default="v0.1", nullable=False)
    ruleset_version: Mapped[str] = mapped_column(String(40), nullable=False)
    regulatory_dataset_version: Mapped[str] = mapped_column(String(40), default="2026-11-11", nullable=False)
    legal_snapshot_date: Mapped[datetime] = mapped_column(Date, nullable=False)
    answers: Mapped[dict] = mapped_column(JSON_TYPE, default=dict, nullable=False)
    outcome: Mapped[str | None] = mapped_column(String(60))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    findings: Mapped[list["AssessmentFinding"]] = relationship(
        back_populates="assessment", cascade="all, delete-orphan"
    )


class AssessmentFinding(Base):
    __tablename__ = "assessment_findings"
    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    assessment_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("assessments.id", ondelete="CASCADE"), nullable=False
    )
    requirement_id: Mapped[str | None] = mapped_column(String(100))
    finding_code: Mapped[str] = mapped_column(String(100), nullable=False)
    applicability_result: Mapped[str] = mapped_column(String(40), default="review_required", nullable=False)
    rationale: Mapped[str] = mapped_column(Text, nullable=False)
    human_review_required: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    assessment: Mapped[Assessment] = relationship(back_populates="findings")

class ControlAssignment(Base):
    __tablename__ = "control_assignments"
    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    organization_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False
    )
    ai_system_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("ai_systems.id", ondelete="CASCADE"), nullable=False, index=True
    )
    control_id: Mapped[str] = mapped_column(
        String(100), ForeignKey("controls.control_id", ondelete="CASCADE"), nullable=False
    )
    owner_name: Mapped[str | None] = mapped_column(String(150))
    status: Mapped[str] = mapped_column(String(40), default="not_started", nullable=False)
    due_date: Mapped[date | None] = mapped_column(Date)
    implementation_note: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    control: Mapped["Control"] = relationship("Control")

    @property
    def control_title(self) -> str:
        return self.control.title if self.control else self.control_id

    @property
    def control_objective(self) -> str:
        return self.control.objective if self.control else ""

    @property
    def priority(self) -> str:
        return self.control.priority if self.control else "P2"