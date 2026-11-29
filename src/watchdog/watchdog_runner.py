import os
import shutil
import hashlib
import logging
import uuid
from pathlib import Path
from sqlalchemy.orm import Session
from src.core.models import (
    Project, Contract, BoqItem, ScheduleMilestone,
    DprSubmission, DprActualItem, WatchdogAlert, AuditLog
)
from src.watchdog.dpr_parser import DPRParser
from src.watchdog.alert_generator import AlertGenerator
from src.computation.schedule_math import ScheduleMathEngine
from src.computation.ld_calculator import LiquidatedDamagesCalculator
from src.retrieval.vector_store import FaissVectorStore
from src.core.config import DPR_PROCESSED_DIR, DELAY_THRESHOLD_DAYS

logger = logging.getLogger(__name__)

class DPRWatchdogRunner:
    def __init__(self, db: Session, vector_store: FaissVectorStore = None):
        self.db = db
        self.vector_store = vector_store or FaissVectorStore()
        self.parser = DPRParser()
        self.math_engine = ScheduleMathEngine()
        self.ld_calc = LiquidatedDamagesCalculator()
        self.alert_gen = AlertGenerator()

    def compute_sha256(self, file_path: str) -> str:
        h = hashlib.sha256()
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                h.update(chunk)
        return h.hexdigest()

    def process_dpr_file(self, file_path: str) -> dict:
        """
        Executes the full autonomous Watchdog workflow on an incoming DPR file.
        """
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"DPR file not found: {file_path}")

        file_hash = self.compute_sha256(file_path)

        # 1. Check duplicate
        existing = self.db.query(DprSubmission).filter_by(file_hash=file_hash).first()
        if existing:
            logger.info(f"DPR {path.name} already processed (ID: {existing.id}). Skipping.")
            return {"status": "ALREADY_PROCESSED", "submission_id": existing.id}

        # 2. Parse file
        parsed_data = self.parser.parse_excel_dpr(file_path)
        project_id = parsed_data["project_id"]

        project = self.db.query(Project).filter_by(id=project_id).first()
        if not project:
            # Fallback to default project if specified project not found
            project = self.db.query(Project).first()
            project_id = project.id if project else "PRJ-APPL-JODHPUR-50MW"

        # 3. Create DPR Submission record in SQL
        submission_id = f"dpr-{uuid.uuid4().hex[:10]}"
        submission = DprSubmission(
            id=submission_id,
            project_id=project_id,
            dpr_date=parsed_data["dpr_date"],
            file_name=path.name,
            file_hash=file_hash,
            extracted_by="DPR_WATCHDOG_AGENT",
            extraction_status="SUCCESS"
        )
        self.db.add(submission)

        # 4. Save Actual Items & Compare with Baseline BOQ
        delayed_items = []
        max_delay_days = 0

        for itm in parsed_data["items"]:
            # Match with baseline BOQ item
            boq_match = self.db.query(BoqItem).filter(
                BoqItem.project_id == project_id,
                BoqItem.item_code == itm["item_code"]
            ).first()

            boq_id = boq_match.id if boq_match else None

            # Insert actual item
            actual_rec = DprActualItem(
                id=f"act-{uuid.uuid4().hex[:10]}",
                dpr_submission_id=submission_id,
                boq_item_id=boq_id,
                activity_name=itm["activity_name"],
                today_quantity=itm["today_quantity"],
                cumulative_quantity=itm["cumulative_quantity"],
                planned_cumulative_quantity=itm["planned_cumulative_quantity"],
                manpower_count=itm["manpower_count"],
                remarks=itm["remarks"]
            )
            self.db.add(actual_rec)

            # Deterministic Variance Check
            planned_cum = itm["planned_cumulative_quantity"]
            actual_cum = itm["cumulative_quantity"]
            variance_res = self.math_engine.calculate_variance(planned_cum, actual_cum)

            # If delayed, estimate slippage days
            if variance_res["is_delayed"]:
                run_rate = itm["today_quantity"] if itm["today_quantity"] > 0 else (actual_cum / 10 if actual_cum > 0 else 100.0)
                delay_days = self.math_engine.estimate_delay_days(planned_cum, actual_cum, run_rate)
                
                if delay_days >= DELAY_THRESHOLD_DAYS:
                    delayed_items.append({
                        "item_code": itm["item_code"],
                        "activity_name": itm["activity_name"],
                        "unit": itm["unit"],
                        "planned_cumulative": planned_cum,
                        "actual_cumulative": actual_cum,
                        "deficit": variance_res["deficit_quantity"],
                        "variance_pct": variance_res["variance_percentage"],
                        "delay_days": delay_days,
                        "remarks": itm["remarks"]
                    })
                    if delay_days > max_delay_days:
                        max_delay_days = delay_days

        self.db.commit()

        # 5. Risk Assessment & LD Exposure Calculation
        alert_created = False
        alert_id = None

        if delayed_items and max_delay_days >= DELAY_THRESHOLD_DAYS:
            # Fetch Contract terms
            contract = self.db.query(Contract).filter_by(project_id=project_id).first()
            ld_rate = contract.ld_rate_per_day if contract else 0.0005
            max_cap = contract.ld_max_cap_percentage if contract else 10.0
            grace_period = contract.grace_period_days if contract else 7
            contract_value = project.total_contract_value if project else 2250000000.0

            # Deterministic LD Calculation
            ld_result = self.ld_calc.calculate_ld(
                contract_value=contract_value,
                days_delayed=max_delay_days,
                ld_rate_per_day=ld_rate,
                max_cap_percentage=max_cap,
                grace_period_days=grace_period
            )

            # Retrieve contract citation from FAISS
            ld_chunks = self.vector_store.search("Clause 14 Liquidated Damages delay penalty cap grace period", top_k=1, project_id=project_id)
            clause_citation = ""
            if ld_chunks:
                clause_citation = f"Ref: {ld_chunks[0]['filename']} (Page {ld_chunks[0].get('page_number')}):\n\"{ld_chunks[0]['chunk_text'][:200]}...\""

            # Draft alert
            draft = self.alert_gen.generate_draft_alert(
                project_name=project.name if project else project_id,
                project_id=project_id,
                dpr_date=str(parsed_data["dpr_date"]),
                delayed_items=delayed_items,
                max_delay_days=max_delay_days,
                ld_result=ld_result,
                contract_clause_citation=clause_citation
            )

            # Insert into Human Approval Queue
            alert_id = f"alt-{uuid.uuid4().hex[:10]}"
            alert = WatchdogAlert(
                id=alert_id,
                project_id=project_id,
                dpr_submission_id=submission_id,
                risk_level=draft["risk_level"],
                delayed_activities=draft["delayed_items_json"],
                delay_days=max_delay_days,
                estimated_ld_exposure=draft["ld_exposure"],
                status="PENDING_APPROVAL",
                draft_email_subject=draft["subject"],
                draft_email_body=draft["body"]
            )
            self.db.add(alert)
            alert_created = True

        # 6. Audit Log
        audit_msg = (
            f"Watchdog analyzed {path.name}: {len(parsed_data['items'])} items checked. "
            f"Delays: {len(delayed_items)} items. Max Slippage: {max_delay_days} days. "
            f"Alert Queued: {alert_created}."
        )
        audit = AuditLog(
            event_type="WATCHDOG_RUN",
            details=audit_msg,
            status="ALERT_GENERATED" if alert_created else "NORMAL"
        )
        self.db.add(audit)
        self.db.commit()

        # 7. Move file to processed folder
        DPR_PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
        dest_path = DPR_PROCESSED_DIR / path.name
        try:
            shutil.move(str(path), str(dest_path))
        except Exception as e:
            logger.warning(f"Could not move {path.name} to processed folder: {e}")

        logger.info(audit_msg)
        return {
            "status": "PROCESSED",
            "submission_id": submission_id,
            "delayed_items_count": len(delayed_items),
            "max_delay_days": max_delay_days,
            "alert_created": alert_created,
            "alert_id": alert_id
        }
