from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from src.core.database import get_db
from src.core.models import Project, Document, DprSubmission, WatchdogAlert, AuditLog

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])

@router.get("/stats")
def get_dashboard_stats(db: Session = Depends(get_db)):
    projects_count = db.query(Project).count()
    documents_count = db.query(Document).count()
    dprs_count = db.query(DprSubmission).count()
    pending_alerts_count = db.query(WatchdogAlert).filter_by(status="PENDING_APPROVAL").count()
    total_alerts_count = db.query(WatchdogAlert).count()

    projects = db.query(Project).all()
    project_list = []
    for p in projects:
        project_list.append({
            "id": p.id,
            "name": p.name,
            "client": p.client_name,
            "capacity": f"{p.capacity_mw} MW",
            "value": f"INR {p.total_contract_value / 10000000:.1f} Cr",
            "completion": str(p.planned_completion_date)
        })

    recent_audits = db.query(AuditLog).order_by(AuditLog.timestamp.desc()).limit(10).all()
    audit_list = []
    for a in recent_audits:
        audit_list.append({
            "id": a.id,
            "event_type": a.event_type,
            "details": a.details,
            "status": a.status,
            "timestamp": a.timestamp.strftime("%Y-%m-%d %H:%M:%S") if a.timestamp else ""
        })

    return {
        "projects_count": projects_count,
        "documents_count": documents_count,
        "dprs_count": dprs_count,
        "pending_alerts_count": pending_alerts_count,
        "total_alerts_count": total_alerts_count,
        "projects": project_list,
        "recent_activities": audit_list
    }
