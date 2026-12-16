from datetime import date, datetime
from sqlalchemy import String, Text, Date, DateTime, ForeignKey, Boolean, Integer, func, JSON
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column
from app.db.base import Base

JSON_TYPE = JSON().with_variant(JSONB(), "postgresql")


class RegulatorySource(Base):
    __tablename__ = "regulatory_sources"
    source_id: Mapped[str] = mapped_column(String(80), primary_key=True)
    framework: Mapped[str] = mapped_column(String(40), nullable=False)
    title: Mapped[str] = mapped_column(String(300), nullable=False)
    version: Mapped[str] = mapped_column(String(100), nullable=False)
    url: Mapped[str] = mapped_column(String(1000), nullable=False)
    legal_force: Mapped[str] = mapped_column(String(60), nullable=False)
    reviewed_on: Mapped[date] = mapped_column(Date, nullable=False)
    notes: Mapped[str | None] = mapped_column(Text)

class RegulatoryRequirement(Base):
    __tablename__ = "regulatory_requirements"
    requirement_id: Mapped[str] = mapped_column(String(100), primary_key=True)
    source_id: Mapped[str] = mapped_column(ForeignKey("regulatory_sources.source_id"), nullable=False)
    framework: Mapped[str] = mapped_column(String(40), nullable=False, index=True)
    citation: Mapped[str] = mapped_column(String(120), nullable=False)
    title: Mapped[str] = mapped_column(String(300), nullable=False)
    obligation_summary: Mapped[str] = mapped_column(Text, nullable=False)
    applies_to_roles: Mapped[list] = mapped_column(JSON_TYPE, nullable=False)
    applicability_conditions: Mapped[list] = mapped_column(JSON_TYPE, nullable=False)
    effective_from: Mapped[date] = mapped_column(Date, nullable=False)
    effective_date_notes: Mapped[str] = mapped_column(Text, nullable=False, default="")
    applicability_mode: Mapped[str] = mapped_column(String(40), nullable=False)
    priority: Mapped[str] = mapped_column(String(5), nullable=False)
    implementation_caveat: Mapped[str] = mapped_column(Text, nullable=False)
    source_url: Mapped[str] = mapped_column(String(1000), nullable=False)
    last_reviewed: Mapped[date] = mapped_column(Date, nullable=False)
    enabled: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

class Control(Base):
    __tablename__ = "controls"
    control_id: Mapped[str] = mapped_column(String(100), primary_key=True)
    title: Mapped[str] = mapped_column(String(250), nullable=False)
    objective: Mapped[str] = mapped_column(Text, nullable=False)
    control_type: Mapped[str] = mapped_column(String(60), nullable=False)
    priority: Mapped[str] = mapped_column(String(5), nullable=False)
    suggested_owner_role: Mapped[str] = mapped_column(String(120), nullable=False)
    illustrative_evidence: Mapped[list] = mapped_column(JSON_TYPE, nullable=False)

class RequirementControlMapping(Base):
    __tablename__ = "requirement_control_mappings"
    requirement_id: Mapped[str] = mapped_column(ForeignKey("regulatory_requirements.requirement_id", ondelete="CASCADE"), primary_key=True)
    control_id: Mapped[str] = mapped_column(ForeignKey("controls.control_id", ondelete="CASCADE"), primary_key=True)
    mapping_type: Mapped[str] = mapped_column(String(60), nullable=False, default="supports_implementation")
    note: Mapped[str] = mapped_column(Text, nullable=False)
