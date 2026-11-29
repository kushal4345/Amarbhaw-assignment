import json
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from pydantic import BaseModel
from sqlalchemy.orm import Session
from src.core.database import get_db
from src.core.models import WatchdogAlert, DprSubmission, DprActualItem, AuditLog
from src.core.config import DPR_INCOMING_DIR
from src.watchdog.watchdog_runner import DPRWatchdogRunner
from src.watchdog.file_monitor import DPRWatchdogMonitor
from src.api.routes_chat import get_vector_store

router = APIRouter(prefix="/api/watchdog", tags=["watchdog"])

# Global monitor instance
_monitor = None
def get_monitor():
    global _monitor
    if _monitor is None:
        _monitor = DPRWatchdogMonitor()
        _monitor.start()
    return _monitor

class ReviewActionRequest(BaseModel):
    action: str # "APPROVE", "REJECT", "MODIFY"
    reviewer_name: str
    reviewer_comments: str
    modified_subject: str = None
    modified_body: str = None

@router.get("/alerts")
def list_alerts(status: str = None, db: Session = Depends(get_db)):
    query = db.query(WatchdogAlert)
    if status:
        query = query.filter_by(status=status)
    alerts = query.order_by(WatchdogAlert.alert_date.desc()).all()
    
    output = []
    for a in alerts:
        output.append({
            "id": a.id,
            "project_id": a.project_id,
            "alert_date": a.alert_date.strftime("%Y-%m-%d %H:%M:%S") if a.alert_date else "",
            "risk_level": a.risk_level,
            "delayed_activities": json.loads(a.delayed_activities) if a.delayed_activities else [],
            "delay_days": a.delay_days,
            "estimated_ld_exposure": a.estimated_ld_exposure,
            "status": a.status,
            "draft_email_subject": a.draft_email_subject,
            "draft_email_body": a.draft_email_body,
            "reviewer_comments": a.reviewer_comments,
            "reviewed_at": a.reviewed_at.strftime("%Y-%m-%d %H:%M:%S") if a.reviewed_at else None,
            "reviewed_by": a.reviewed_by
        })
    return output

@router.post("/alerts/{alert_id}/action")
def review_alert(alert_id: str, req: ReviewActionRequest, db: Session = Depends(get_db)):
    alert = db.query(WatchdogAlert).filter_by(id=alert_id).first()
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")

    new_status = "APPROVED" if req.action.upper() == "APPROVE" else ("REJECTED" if req.action.upper() == "REJECT" else "MODIFIED")
    alert.status = new_status
    alert.reviewed_by = req.reviewer_name
    alert.reviewer_comments = req.reviewer_comments
    alert.reviewed_at = datetime.utcnow()

    if req.modified_subject:
        alert.draft_email_subject = req.modified_subject
    if req.modified_body:
        alert.draft_email_body = req.modified_body

    audit = AuditLog(
        event_type="APPROVAL_DECISION",
        details=f"Alert {alert.id} set to {new_status} by {req.reviewer_name}. Note: {req.reviewer_comments}",
        status=new_status
    )
    db.add(audit)
    db.commit()

    return {"status": "SUCCESS", "alert_id": alert.id, "new_status": new_status}

@router.post("/scan")
def trigger_manual_scan(db: Session = Depends(get_db)):
    monitor = get_monitor()
    results = monitor.scan_now()
    return {"status": "SUCCESS", "processed_files": results}

@router.post("/upload_dpr")
async def upload_dpr_file(file: UploadFile = File(...), db: Session = Depends(get_db)):
    DPR_INCOMING_DIR.mkdir(parents=True, exist_ok=True)
    target = DPR_INCOMING_DIR / file.filename
    with open(target, "wb") as buffer:
        import shutil
        shutil.copyfileobj(file.file, buffer)

    vs = get_vector_store()
    runner = DPRWatchdogRunner(db, vs)
    result = runner.process_dpr_file(str(target))
    return result

@router.get("/submissions")
def list_dpr_submissions(db: Session = Depends(get_db)):
    subs = db.query(DprSubmission).order_by(DprSubmission.dpr_date.desc()).all()
    output = []
    for s in subs:
        output.append({
            "id": s.id,
            "project_id": s.project_id,
            "dpr_date": str(s.dpr_date),
            "file_name": s.file_name,
            "extracted_by": s.extracted_by,
            "extraction_status": s.extraction_status,
            "created_at": s.created_at.strftime("%Y-%m-%d %H:%M:%S") if s.created_at else "",
            "items_count": len(s.actual_items),
            "alerts_count": len(s.alerts)
        })
    return output
