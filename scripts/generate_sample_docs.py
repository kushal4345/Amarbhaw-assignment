import os
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

def generate_pdf_contract(output_path: str):
    doc = SimpleDocTemplate(output_path, pagesize=letter, rightMargin=40, leftMargin=40, topMargin=40, bottomMargin=40)
    styles = getSampleStyleSheet()
    normal = styles['Normal']
    
    title_style = ParagraphStyle(
        'ContractTitle',
        parent=styles['Heading1'],
        fontSize=16,
        leading=20,
        alignment=1, # Center
        spaceAfter=15,
        textColor=colors.HexColor("#1A365D")
    )
    
    h2_style = ParagraphStyle(
        'SectionHeading',
        parent=styles['Heading2'],
        fontSize=12,
        leading=16,
        spaceBefore=12,
        spaceAfter=6,
        textColor=colors.HexColor("#2B6CB0")
    )

    body_style = ParagraphStyle(
        'ContractBody',
        parent=styles['Normal'],
        fontSize=10,
        leading=14,
        spaceAfter=8
    )

    story = []
    
    # Title
    story.append(Paragraph("AMARBHAW POWER PRIVATE LIMITED (APPL)", title_style))
    story.append(Paragraph("ENGINEERING, PROCUREMENT, AND CONSTRUCTION (EPC) CONTRACT", ParagraphStyle('Sub', parent=title_style, fontSize=12, leading=15)))
    story.append(Paragraph("Contract No: APPL/EPC/2026/SOL-042 | Project: 50 MW Bhadla Solar Park, Jodhpur", ParagraphStyle('Meta', parent=normal, fontSize=9, alignment=1, textColor=colors.gray)))
    story.append(Spacer(1, 15))

    # Section 1: Parties and Contract Value
    story.append(Paragraph("1. CONTRACT PARTIES AND TOTAL VALUE", h2_style))
    story.append(Paragraph("This EPC Agreement is executed between <b>Rajasthan Urja Vikas Nigam Ltd (RUVNL)</b> (the 'Employer') and <b>Amarbhaw Power Pvt. Ltd. (APPL)</b> (the 'EPC Contractor').", body_style))
    story.append(Paragraph("The total agreed contract value for the complete design, engineering, procurement, construction, testing, and commissioning of the 50 MW Grid Connected Solar PV Plant is <b>INR 2,250,000,000 (Indian Rupees Two Hundred Twenty-Five Crores Only)</b> inclusive of all statutory taxes and duties.", body_style))
    story.append(Spacer(1, 10))

    # Section 2: Scope of Work
    story.append(Paragraph("2. SCOPE OF WORK AND TECHNICAL SPECIFICATIONS", h2_style))
    story.append(Paragraph("The scope of work comprises the turnkey execution of:", body_style))
    story.append(Paragraph("• <b>Civil Works:</b> Site leveling, boundary wall, control room building, and 35,000 Nos. bored cast-in-situ reinforced cement concrete (RCC) piles (300mm diameter, minimum 2.5m embedment depth).", body_style))
    story.append(Paragraph("• <b>Mounting Structures:</b> Supply and erection of 1,800 MT of hot-dip galvanized steel Module Mounting Structures (MMS) engineered for wind speed resistance up to 170 km/h.", body_style))
    story.append(Paragraph("• <b>Solar PV Modules:</b> Installation of 92,600 Nos. Tier-1 Mono PERC Bifacial Solar PV Modules of minimum 540Wp individual rating.", body_style))
    story.append(Paragraph("• <b>Power Conditioning:</b> 16 Nos. 3.125 MVA outdoor central inverter stations equipped with integrated SCADA and remote monitoring.", body_style))
    story.append(Paragraph("• <b>Evacuation System:</b> 33kV/132kV Pooling Substation with power transformers and double bus switchyard.", body_style))
    story.append(Spacer(1, 10))

    # Section 3: Liquidated Damages (CRITICAL CLAUSE)
    story.append(Paragraph("3. CLAUSE 14: LIQUIDATED DAMAGES FOR DELAY (LD)", h2_style))
    story.append(Paragraph("<b>14.1 Milestone Deadlines:</b> The Contractor shall strictly adhere to the project milestone completion dates specified in Schedule B. Commercial Operation Date (COD) must be achieved within 180 calendar days from the Effective Date.", body_style))
    story.append(Paragraph("<b>14.2 Delay Penalties:</b> If the Contractor fails to achieve milestone completion or project COD within the stipulated timeline, the Employer shall levy <b>Liquidated Damages (LD) at the rate of 0.05% (zero point zero five percent) of the Total Contract Value for each calendar day of delay</b>.", body_style))
    story.append(Paragraph("<b>14.3 Grace Period:</b> A grace period of <b>7 (seven) calendar days</b> shall be permitted before liquidated damages commence. If the milestone delay exceeds 7 days, liquidated damages shall accrue from the first day following the grace period.", body_style))
    story.append(Paragraph("<b>14.4 Maximum Cap:</b> The total aggregate amount of Liquidated Damages leviable under this Contract shall be subject to an absolute ceiling of <b>10.0% (ten percent) of the Total Contract Value (equivalent to INR 22.50 Crores)</b>.", body_style))
    story.append(Spacer(1, 10))

    # Section 4: Eligibility & Warranties
    story.append(Paragraph("4. ELIGIBILITY CRITERIA AND WARRANTIES", h2_style))
    story.append(Paragraph("• The Contractor must have executed at least 100 MW of cumulative utility-scale solar EPC projects in India during the preceding three financial years.", body_style))
    story.append(Paragraph("• Modules must carry a 12-year product warranty and a 25-year linear performance degradation warranty not exceeding 0.55% annual degradation after Year 1.", body_style))
    story.append(Paragraph("• Inverters shall be warranted against all manufacturing defects for a continuous period of 60 months from the date of grid synchronization.", body_style))
    
    doc.build(story)
    print(f"Generated PDF Contract: {output_path}")

def generate_excel_boq(output_path: str):
    wb = openpyxl.Workbook()
    
    # Sheet 1: Civil & Piling
    ws1 = wb.active
    ws1.title = "Civil & Foundations"
    
    headers = ["Item Code", "Item Description", "Unit", "Planned Quantity", "Unit Rate (INR)", "Total Amount (INR)"]
    ws1.append(headers)
    
    civil_rows = [
        ["CIVIL-PILING-01", "Bored Cast-in-situ RCC Piling work (300mm dia, 2.5m depth)", "Nos", 35000, 1200, 42000000],
        ["CIVIL-CONC-02", "M25 Grade Ready Mix Concrete for invertor foundations", "Cum", 4500, 6800, 30600000],
        ["CIVIL-FENCE-03", "Chain link boundary security fencing with MS posts", "Meters", 12000, 1100, 13200000],
        ["CIVIL-ROAD-04", "Internal WBM pathways and peripheral bitumen roads", "Km", 18, 950000, 17100000]
    ]
    for r in civil_rows:
        ws1.append(r)
        
    # Sheet 2: Structures & Modules
    ws2 = wb.create_sheet(title="Structures & Modules")
    ws2.append(headers)
    struct_rows = [
        ["MMS-STRUCT-02", "Module Mounting Structure (MMS) Galvanized Steel Erection", "MT", 1800, 85000, 153000000],
        ["SOLAR-MOD-03", "Mono PERC Bifacial Solar PV Modules 540Wp Installation", "Nos", 92600, 11500, 1064900000],
        ["INV-PCU-04", "Central Inverter Stations 3.125 MVA with SCADA", "Nos", 16, 4500000, 72000000],
        ["CABLE-DC-05", "Solar DC Cables 1x4 sqmm XLPO insulated copper", "Meters", 250000, 65, 16250000]
    ]
    for r in struct_rows:
        ws2.append(r)

    # Sheet 3: Substation
    ws3 = wb.create_sheet(title="Substation & Grid")
    ws3.append(headers)
    ws3.append(["TRANS-SUB-06", "33kV/132kV Pooling Substation & Switchyard Turnkey", "Lot", 1, 185000000, 185000000])

    wb.save(output_path)
    print(f"Generated Excel BOQ: {output_path}")

def generate_vendor_email(output_path: str):
    email_text = """From: r.sharma@tata-solar-supply.com
To: procurement@appl.com, projectmanager.bhadla@appl.com
Date: Mon, 17 Nov 2026 10:15:30 +0530
Subject: Shipment Dispatch Update: 540Wp Mono PERC Modules - Bhadla Solar Project
MIME-Version: 1.0
Content-Type: text/plain; charset=UTF-8

Dear APPL Project Management Team,

This is with reference to Purchase Order APPL/PO/2026/MOD-088 for the supply of 92,600 Nos. of 540Wp Mono PERC Bifacial Solar PV Modules for the 50 MW Bhadla Solar Park project.

We would like to confirm the dispatch schedule:
1. Batch 1 (30,000 modules): Dispatched from Mundra Port warehouse on Nov 14, 2026. Expected delivery at Bhadla site: Nov 22, 2026.
2. Batch 2 (35,000 modules): Factory QA inspection completed on Nov 16. Container loading in progress. Expected site arrival: Dec 05, 2026.
3. Batch 3 (27,600 modules): Slated for factory dispatch on Dec 12, 2026.

Material delivery deadline as per PO terms is December 25, 2026. Please ensure designated unloading cranes and covered storage yards are prepared at Bhadla site.

Best regards,
Ramesh Sharma
Head - Key Accounts & Logistics
Tata Power Solar Systems Ltd.
"""
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(email_text)
    print(f"Generated Vendor Email: {output_path}")

def generate_sample_dprs(dir_path: Path):
    # 1. Normal DPR (Progress on track)
    wb_normal = openpyxl.Workbook()
    ws_norm = wb_normal.active
    ws_norm.title = "DPR_Daily_Progress"
    
    ws_norm.append(["Project ID", "PRJ-APPL-JODHPUR-50MW"])
    ws_norm.append(["DPR Date", "2026-11-20"])
    ws_norm.append(["Site Engineer", "Virendra Singh (Civil Lead)"])
    ws_norm.append(["Weather", "Clear, 32°C"])
    ws_norm.append([])
    
    headers = ["Item Code", "Activity Name", "Unit", "Planned Cum Qty", "Actual Today Qty", "Actual Cum Qty", "Manpower", "Status / Remarks"]
    ws_norm.append(headers)
    ws_norm.append(["CIVIL-PILING-01", "Bored Cast-in-situ RCC Piling work", "Nos", 18000, 450, 18200, 42, "Progress on track. Rig machines working at 100% capacity."])
    ws_norm.append(["MMS-STRUCT-02", "Module Mounting Structure (MMS) Galvanized Steel", "MT", 350, 15, 360, 25, "Assembly teams aligned with foundation handover."])
    ws_norm.append(["SOLAR-MOD-03", "Mono PERC Bifacial Solar PV Modules Installation", "Nos", 0, 0, 0, 0, "Awaiting first module delivery."])
    
    normal_path = dir_path / "DPR_2026_11_20_Normal.xlsx"
    wb_normal.save(normal_path)
    print(f"Generated Normal DPR: {normal_path}")

    # 2. Delayed DPR (Critical Delay in Piling & MMS)
    wb_delayed = openpyxl.Workbook()
    ws_del = wb_delayed.active
    ws_del.title = "DPR_Daily_Progress"
    
    ws_del.append(["Project ID", "PRJ-APPL-JODHPUR-50MW"])
    ws_del.append(["DPR Date", "2026-11-25"])
    ws_del.append(["Site Engineer", "Virendra Singh (Civil Lead)"])
    ws_del.append(["Weather", "Dust storm, 34°C"])
    ws_del.append([])
    
    ws_del.append(headers)
    # Target was 24,000 piles by Nov 25, but only 16,800 achieved! (7,200 piles deficit = 12 days delayed)
    ws_del.append(["CIVIL-PILING-01", "Bored Cast-in-situ RCC Piling work", "Nos", 24000, 110, 16800, 18, "Severe delay due to rig mechanical breakdown and labor strike. Piling falling 12 days behind critical path."])
    ws_del.append(["MMS-STRUCT-02", "Module Mounting Structure (MMS) Galvanized Steel", "MT", 700, 5, 420, 12, "Structure erection stalled waiting for pile foundations."])
    ws_del.append(["SOLAR-MOD-03", "Mono PERC Bifacial Solar PV Modules Installation", "Nos", 5000, 0, 0, 0, "Unloading delayed."])

    delayed_path = dir_path / "DPR_2026_11_25_Delayed.xlsx"
    wb_delayed.save(delayed_path)
    print(f"Generated Delayed DPR: {delayed_path}")

if __name__ == "__main__":
    sample_dir = Path(__file__).resolve().parent.parent / "sample_data"
    sample_dir.mkdir(parents=True, exist_ok=True)
    
    generate_pdf_contract(str(sample_dir / "Contract_APPL_Jodhpur_Solar.pdf"))
    generate_excel_boq(str(sample_dir / "BOQ_Jodhpur_Solar.xlsx"))
    generate_vendor_email(str(sample_dir / "Vendor_Delivery_Schedule.eml"))
    generate_sample_dprs(sample_dir)
