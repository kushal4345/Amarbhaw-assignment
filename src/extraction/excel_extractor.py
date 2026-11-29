import openpyxl
import pandas as pd
from pathlib import Path

class ExcelExtractor:
    def extract(self, file_path: str) -> list[dict]:
        """
        Extracts content from an Excel spreadsheet.
        Returns a list of dicts:
        [
            {
                "sheet_name": str,
                "cell_range": str,
                "text": str,
                "structured_rows": list[dict]
            }
        ]
        """
        wb = openpyxl.load_workbook(file_path, data_only=True)
        results = []

        for sheet_name in wb.sheetnames:
            ws = wb[sheet_name]
            max_row = ws.max_row
            max_col = ws.max_column

            if max_row < 1 or max_col < 1:
                continue

            cell_range = f"A1:{openpyxl.utils.get_column_letter(max_col)}{max_row}"
            
            # Read into pandas DataFrame
            try:
                df = pd.read_excel(file_path, sheet_name=sheet_name)
                df = df.dropna(how="all")
                structured_rows = df.to_dict(orient="records")
                
                # Format as readable textual table representation
                text_lines = [f"=== Sheet: {sheet_name} (Range: {cell_range}) ==="]
                for idx, row in df.iterrows():
                    row_str = " | ".join([f"{col}: {val}" for col, val in row.items() if pd.notna(val)])
                    if row_str.strip():
                        text_lines.append(f"Row {idx+2}: {row_str}")
                
                text = "\n".join(text_lines)
            except Exception:
                # Fallback directly to iterating cells
                rows_text = []
                for row in ws.iter_rows(values_only=True):
                    non_empty = [str(c) for c in row if c is not None]
                    if non_empty:
                        rows_text.append(" | ".join(non_empty))
                text = f"=== Sheet: {sheet_name} ===\n" + "\n".join(rows_text)
                structured_rows = []

            results.append({
                "sheet_name": sheet_name,
                "cell_range": cell_range,
                "text": text,
                "structured_rows": structured_rows
            })

        wb.close()
        return results
