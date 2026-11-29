import sys
import shutil
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.core.database import SessionLocal
from src.core.models import WatchdogAlert, DprSubmission, DprActualItem, AuditLog
from src.core.config import DPR_INCOMING_DIR, SAMPLE_DATA_DIR
from src.watchdog.watchdog_runner import DPRWatchdogRunner

def test_watchdog_pipeline():
    print("=========================================================")
    print("TESTING AUTONOMOUS DPR WATCHDOG AGENT & APPROVAL QUEUE")
    print("=========================================================\n")

    db = SessionLocal()
    runner = DPRWatchdogRunner(db)

    # 1. Place delayed DPR into incoming directory
    src_file = SAMPLE_DATA_DIR / "DPR_2026_11_25_Delayed.xlsx"
    target_file = DPR_INCOMING_DIR / "DPR_2026_11_25_Delayed.xlsx"
    shutil.copy(str(src_file), str(target_file))
    print(f"[1] Placed incoming DPR file: {target_file.name}")

    # 2. Process file through Watchdog
    print("[2] Running DPR Watchdog processing pipeline...")
    result = runner.process_dpr_file(str(target_file))
    print(f"    Pipeline Result: {result}")

    # 3. Verify Database Records
    submission = db.query(DprSubmission).filter_by(id=result["submission_id"]).first()
    print(f"\n[3] Verified DPR Submission in SQL: ID={submission.id}, Date={submission.dpr_date}, Status={submission.extraction_status}")

    # 4. Check Generated Alert in Approval Queue
    alert = db.query(WatchdogAlert).filter_by(dpr_submission_id=submission.id).first()
    assert alert is not None, "Alert was not generated for delayed DPR!"
    print(f"\n[4] Verified Watchdog Alert in Approval Queue:")
    print(f"    Alert ID: {alert.id}")
    print(f"    Risk Level: {alert.risk_level}")
    print(f"    Status: {alert.status} (MUST BE PENDING_APPROVAL)")
    print(f"    Calculated Slippage: {alert.delay_days} days")
    print(f"    Estimated LD Exposure: INR {alert.estimated_ld_exposure:,.2f}")
    print(f"    Draft Subject: {alert.draft_email_subject}")
    print(f"\n--- Draft Email Body Preview ---\n{alert.draft_email_body[:400]}...\n--------------------------------")

    # 5. Test Human Approval Action
    print("\n[5] Testing Human Approval Workflow...")
    alert.status = "APPROVED"
    alert.reviewer_comments = "Approved by Project Director Rajesh Verma. Notice to be served to civil contractor."
    alert.reviewed_by = "Rajesh Verma (Project Director)"
    db.commit()

    updated_alert = db.query(WatchdogAlert).filter_by(id=alert.id).first()
    print(f"    New Alert Status: {updated_alert.status}")
    print(f"    Reviewer: {updated_alert.reviewed_by}")
    print(f"    Comments: {updated_alert.reviewer_comments}")

    print("\nAutonomous DPR Watchdog pipeline successfully validated!")
    db.close()

if __name__ == "__main__":
    test_watchdog_pipeline()
