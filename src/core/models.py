from datetime import datetime
from sqlalchemy import (
    Column, String, Integer, Float, Date, DateTime, Text, Boolean, ForeignKey
)
from sqlalchemy.orm import relationship
from src.core.database import Base

class Project(Base):
    __tablename__ = "projects"

    id = Column(String(50), primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    client_name = Column(String(255), nullable=False)
    capacity_mw = Column(Float, nullable=True)
    location = Column(String(255), nullable=True)
    start_date = Column(Date, nullable=False)
    planned_completion_date = Column(Date, nullable=False)
    total_contract_value = Column(Float, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    contracts = relationship("Contract", back_populates="project", cascade="all, delete-orphan")
    boq_items = relationship("BoqItem", back_populates="project", cascade="all, delete-orphan")
    milestones = relationship("ScheduleMilestone", back_populates="project", cascade="all, delete-orphan")
    dpr_submissions = relationship("DprSubmission", back_populates="project", cascade="all, delete-orphan")
    documents = relationship("Document", back_populates="project", cascade="all, delete-orphan")
    alerts = relationship("WatchdogAlert", back_populates="project", cascade="all, delete-orphan")


class Contract(Base):
    __tablename__ = "contracts"

    id = Column(String(50), primary_key=True)
    project_id = Column(String(50), ForeignKey("projects.id"), nullable=False)
    contract_number = Column(String(100), nullable=False)
    ld_rate_per_day = Column(Float, default=0.0005) # 0.05% per day (0.0005)
    ld_max_cap_percentage = Column(Float, default=10.0) # 10%
    grace_period_days = Column(Integer, default=7)
    created_at = Column(DateTime, default=datetime.utcnow)

    project = relationship("Project", back_populates="contracts")


class BoqItem(Base):
    __tablename__ = "boq_items"

    id = Column(String(50), primary_key=True)
    project_id = Column(String(50), ForeignKey("projects.id"), nullable=False)
    item_code = Column(String(50), nullable=False, index=True)
    description = Column(Text, nullable=False)
    unit = Column(String(20), nullable=False)
    planned_quantity = Column(Float, nullable=False)
    unit_rate = Column(Float, nullable=False)
    total_amount = Column(Float, nullable=False)

    project = relationship("Project", back_populates="boq_items")
    actuals = relationship("DprActualItem", back_populates="boq_item")


class ScheduleMilestone(Base):
    __tablename__ = "schedule_milestones"

    id = Column(String(50), primary_key=True)
    project_id = Column(String(50), ForeignKey("projects.id"), nullable=False)
    activity_name = Column(String(255), nullable=False)
    planned_start_date = Column(Date, nullable=False)
    planned_end_date = Column(Date, nullable=False)
    weightage_percentage = Column(Float, default=0.0)
    is_critical_path = Column(Boolean, default=False)

    project = relationship("Project", back_populates="milestones")


class DprSubmission(Base):
    __tablename__ = "dpr_submissions"

    id = Column(String(50), primary_key=True)
    project_id = Column(String(50), ForeignKey("projects.id"), nullable=False)
    dpr_date = Column(Date, nullable=False)
    file_name = Column(String(255), nullable=False)
    file_hash = Column(String(64), unique=True, nullable=False)
    extracted_by = Column(String(50), default="WATCHDOG")
    extraction_status = Column(String(20), default="SUCCESS")
    created_at = Column(DateTime, default=datetime.utcnow)

    project = relationship("Project", back_populates="dpr_submissions")
    actual_items = relationship("DprActualItem", back_populates="dpr_submission", cascade="all, delete-orphan")
    alerts = relationship("WatchdogAlert", back_populates="dpr_submission", cascade="all, delete-orphan")


class DprActualItem(Base):
    __tablename__ = "dpr_actual_items"

    id = Column(String(50), primary_key=True)
    dpr_submission_id = Column(String(50), ForeignKey("dpr_submissions.id"), nullable=False)
    boq_item_id = Column(String(50), ForeignKey("boq_items.id"), nullable=True)
    activity_name = Column(String(255), nullable=False)
    today_quantity = Column(Float, default=0.0)
    cumulative_quantity = Column(Float, default=0.0)
    planned_cumulative_quantity = Column(Float, default=0.0)
    manpower_count = Column(Integer, default=0)
    remarks = Column(Text, nullable=True)

    dpr_submission = relationship("DprSubmission", back_populates="actual_items")
    boq_item = relationship("BoqItem", back_populates="actuals")


class Document(Base):
    __tablename__ = "documents"

    id = Column(String(50), primary_key=True)
    project_id = Column(String(50), ForeignKey("projects.id"), nullable=True)
    filename = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)
    doc_type = Column(String(50), nullable=False) # TENDER, CONTRACT, BOQ, DPR, EMAIL, GENERAL
    file_hash = Column(String(64), unique=True, nullable=False)
    page_count = Column(Integer, default=1)
    status = Column(String(20), default="INDEXED")
    upload_timestamp = Column(DateTime, default=datetime.utcnow)

    project = relationship("Project", back_populates="documents")
    chunks = relationship("DocumentChunk", back_populates="document", cascade="all, delete-orphan")


class DocumentChunk(Base):
    __tablename__ = "document_chunks"

    id = Column(String(50), primary_key=True) # Matches FAISS metadata
    document_id = Column(String(50), ForeignKey("documents.id"), nullable=False)
    page_number = Column(Integer, nullable=True)
    sheet_name = Column(String(100), nullable=True)
    cell_range = Column(String(50), nullable=True)
    section = Column(String(200), nullable=True)
    chunk_text = Column(Text, nullable=False)
    vector_id = Column(Integer, nullable=True) # ID index in FAISS

    document = relationship("Document", back_populates="chunks")


class WatchdogAlert(Base):
    __tablename__ = "watchdog_alerts"

    id = Column(String(50), primary_key=True)
    project_id = Column(String(50), ForeignKey("projects.id"), nullable=False)
    dpr_submission_id = Column(String(50), ForeignKey("dpr_submissions.id"), nullable=True)
    alert_date = Column(DateTime, default=datetime.utcnow)
    risk_level = Column(String(20), nullable=False) # LOW, MEDIUM, CRITICAL
    delayed_activities = Column(Text, nullable=False) # JSON list
    delay_days = Column(Integer, default=0)
    estimated_ld_exposure = Column(Float, default=0.0)
    status = Column(String(20), default="PENDING_APPROVAL") # PENDING_APPROVAL, APPROVED, REJECTED, MODIFIED
    draft_email_subject = Column(Text, nullable=True)
    draft_email_body = Column(Text, nullable=True)
    reviewer_comments = Column(Text, nullable=True)
    reviewed_at = Column(DateTime, nullable=True)
    reviewed_by = Column(String(100), nullable=True)

    project = relationship("Project", back_populates="alerts")
    dpr_submission = relationship("DprSubmission", back_populates="alerts")


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    event_type = Column(String(50), nullable=False) # INGESTION, CHAT_QUERY, WATCHDOG_RUN, APPROVAL
    details = Column(Text, nullable=False)
    status = Column(String(20), nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow)
