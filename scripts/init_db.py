import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import datetime
from src.core.database import engine, SessionLocal, Base
from src.core.models import Project, Contract, BoqItem, ScheduleMilestone, AuditLog

def init_database():
    print("Initializing Database tables...")
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    # Check if seed project already exists
    project_id = "PRJ-APPL-JODHPUR-50MW"
    existing_project = db.query(Project).filter_by(id=project_id).first()
    if existing_project:
        print("Database already contains seed data for PRJ-APPL-JODHPUR-50MW.")
        db.close()
        return

    print("Seeding initial APPL EPC Project data...")
    today = datetime.date.today()
    start_date = today - datetime.timedelta(days=45)
    planned_completion = start_date + datetime.timedelta(days=180)

    # 1. Project Master
    project = Project(
        id=project_id,
        name="50 MW Grid Connected Solar PV Plant at Bhadla Solar Park",
        client_name="Rajasthan Urja Vikas Nigam Ltd (RUVNL)",
        capacity_mw=50.0,
        location="Bhadla Solar Park, Jodhpur, Rajasthan",
        start_date=start_date,
        planned_completion_date=planned_completion,
        total_contract_value=2250000000.0, # 225 Crores INR
    )
    db.add(project)

    # 2. Contract Terms
    contract = Contract(
        id="CNT-APPL-2026-042",
        project_id=project_id,
        contract_number="APPL/EPC/2026/SOL-042",
        ld_rate_per_day=0.0005, # 0.05% per day
        ld_max_cap_percentage=10.0, # 10% max cap (INR 22.5 Crores)
        grace_period_days=7
    )
    db.add(contract)

    # 3. BOQ Items
    boq_items = [
        BoqItem(
            id="BOQ-001",
            project_id=project_id,
            item_code="CIVIL-PILING-01",
            description="Bored Cast-in-situ RCC Piling work (300mm dia, 2.5m depth)",
            unit="Nos",
            planned_quantity=35000.0,
            unit_rate=1200.0,
            total_amount=42000000.0
        ),
        BoqItem(
            id="BOQ-002",
            project_id=project_id,
            item_code="MMS-STRUCT-02",
            description="Module Mounting Structure (MMS) Galvanized Steel Erection",
            unit="MT",
            planned_quantity=1800.0,
            unit_rate=85000.0,
            total_amount=153000000.0
        ),
        BoqItem(
            id="BOQ-003",
            project_id=project_id,
            item_code="SOLAR-MOD-03",
            description="Mono PERC Bifacial Solar PV Modules 540Wp Installation",
            unit="Nos",
            planned_quantity=92600.0,
            unit_rate=11500.0,
            total_amount=1064900000.0
        ),
        BoqItem(
            id="BOQ-004",
            project_id=project_id,
            item_code="INV-PCU-04",
            description="Central Inverter Stations 3.125 MVA with SCADA Integration",
            unit="Nos",
            planned_quantity=16.0,
            unit_rate=4500000.0,
            total_amount=72000000.0
        ),
        BoqItem(
            id="BOQ-005",
            project_id=project_id,
            item_code="CABLE-DC-05",
            description="Solar DC Cables 1x4 sqmm XLPO insulated copper",
            unit="Meters",
            planned_quantity=250000.0,
            unit_rate=65.0,
            total_amount=16250000.0
        ),
        BoqItem(
            id="BOQ-006",
            project_id=project_id,
            item_code="TRANS-SUB-06",
            description="33kV/132kV Pooling Substation & Switchyard Turnkey",
            unit="Lot",
            planned_quantity=1.0,
            unit_rate=185000000.0,
            total_amount=185000000.0
        )
    ]
    db.add_all(boq_items)

    # 4. Schedule Milestones
    milestones = [
        ScheduleMilestone(
            id="MS-01",
            project_id=project_id,
            activity_name="Site Grading and Boundary Fencing",
            planned_start_date=start_date,
            planned_end_date=start_date + datetime.timedelta(days=20),
            weightage_percentage=5.0,
            is_critical_path=False
        ),
        ScheduleMilestone(
            id="MS-02",
            project_id=project_id,
            activity_name="Bored Cast-in-situ RCC Piling work",
            planned_start_date=start_date + datetime.timedelta(days=15),
            planned_end_date=start_date + datetime.timedelta(days=60),
            weightage_percentage=20.0,
            is_critical_path=True
        ),
        ScheduleMilestone(
            id="MS-03",
            project_id=project_id,
            activity_name="Module Mounting Structure (MMS) Galvanized Steel Erection",
            planned_start_date=start_date + datetime.timedelta(days=45),
            planned_end_date=start_date + datetime.timedelta(days=95),
            weightage_percentage=25.0,
            is_critical_path=True
        ),
        ScheduleMilestone(
            id="MS-04",
            project_id=project_id,
            activity_name="Mono PERC Bifacial Solar PV Modules 540Wp Installation",
            planned_start_date=start_date + datetime.timedelta(days=70),
            planned_end_date=start_date + datetime.timedelta(days=130),
            weightage_percentage=30.0,
            is_critical_path=True
        ),
        ScheduleMilestone(
            id="MS-05",
            project_id=project_id,
            activity_name="Central Inverter Stations 3.125 MVA with SCADA",
            planned_start_date=start_date + datetime.timedelta(days=100),
            planned_end_date=start_date + datetime.timedelta(days=150),
            weightage_percentage=15.0,
            is_critical_path=True
        ),
        ScheduleMilestone(
            id="MS-06",
            project_id=project_id,
            activity_name="Grid Synchronization & Commercial Operation Date (COD)",
            planned_start_date=start_date + datetime.timedelta(days=150),
            planned_end_date=planned_completion,
            weightage_percentage=5.0,
            is_critical_path=True
        )
    ]
    db.add_all(milestones)

    # 5. Audit Log Entry
    audit = AuditLog(
        event_type="SYSTEM_INIT",
        details="Database schema initialized and seed project PRJ-APPL-JODHPUR-50MW created successfully.",
        status="SUCCESS"
    )
    db.add(audit)

    db.commit()
    db.close()
    print("Database initialization and seeding completed successfully.")

if __name__ == "__main__":
    init_database()
