import re
import datetime
import openpyxl
from pathlib import Path

class DPRParser:
    def parse_excel_dpr(self, file_path: str) -> dict:
        """
        Parses a structured DPR Excel sheet.
        Returns:
        {
            "project_id": str,
            "dpr_date": date,
            "engineer": str,
            "weather": str,
            "items": [
                {
                    "item_code": str,
                    "activity_name": str,
                    "unit": str,
                    "planned_cumulative_quantity": float,
                    "today_quantity": float,
                    "cumulative_quantity": float,
                    "manpower_count": int,
                    "remarks": str
                }
            ]
        }
        """
        wb = openpyxl.load_workbook(file_path, data_only=True)
        ws = wb.active

        project_id = "PRJ-APPL-JODHPUR-50MW"
        dpr_date = datetime.date.today()
        engineer = "Field Site Engineer"
        weather = "Normal"
        items = []

        header_row_idx = None

        # Inspect top metadata rows
        for row_idx, row in enumerate(ws.iter_rows(values_only=True), 1):
            if not row or all(v is None for v in row):
                continue
            first_val = str(row[0]).strip().lower() if row[0] is not None else ""

            if "project" in first_val and len(row) > 1 and row[1]:
                project_id = str(row[1]).strip()
            elif "date" in first_val and len(row) > 1 and row[1]:
                raw_d = row[1]
                if isinstance(raw_d, (datetime.date, datetime.datetime)):
                    dpr_date = raw_d if isinstance(raw_d, datetime.date) else raw_d.date()
                else:
                    try:
                        dpr_date = datetime.datetime.strptime(str(raw_d).strip(), "%Y-%m-%d").date()
                    except Exception:
                        pass
            elif "engineer" in first_val and len(row) > 1 and row[1]:
                engineer = str(row[1]).strip()
            elif "weather" in first_val and len(row) > 1 and row[1]:
                weather = str(row[1]).strip()
            elif "item code" in first_val or "code" in first_val or "activity" in first_val:
                header_row_idx = row_idx
                break

        # If header found, extract line items
        if header_row_idx:
            for row in ws.iter_rows(min_row=header_row_idx + 1, values_only=True):
                if not row or all(v is None for v in row):
                    continue
                code = str(row[0]).strip() if row[0] is not None else ""
                if not code or code.lower() in ["none", "total", "subtotal"]:
                    continue

                activity = str(row[1]).strip() if len(row) > 1 and row[1] is not None else "General Activity"
                unit = str(row[2]).strip() if len(row) > 2 and row[2] is not None else "Nos"
                
                def parse_num(val):
                    try:
                        return float(val) if val is not None else 0.0
                    except Exception:
                        return 0.0

                planned_cum = parse_num(row[3]) if len(row) > 3 else 0.0
                today_qty = parse_num(row[4]) if len(row) > 4 else 0.0
                actual_cum = parse_num(row[5]) if len(row) > 5 else 0.0
                manpower = int(parse_num(row[6])) if len(row) > 6 else 0
                remarks = str(row[7]).strip() if len(row) > 7 and row[7] is not None else ""

                items.append({
                    "item_code": code,
                    "activity_name": activity,
                    "unit": unit,
                    "planned_cumulative_quantity": planned_cum,
                    "today_quantity": today_qty,
                    "cumulative_quantity": actual_cum,
                    "manpower_count": manpower,
                    "remarks": remarks
                })

        wb.close()
        return {
            "project_id": project_id,
            "dpr_date": dpr_date,
            "engineer": engineer,
            "weather": weather,
            "items": items
        }
