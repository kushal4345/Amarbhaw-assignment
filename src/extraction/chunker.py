import re
import uuid

class DocumentChunker:
    def __init__(self, chunk_size: int = 600, chunk_overlap: int = 100):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    def split_text(self, text: str) -> list[str]:
        """
        Splits text recursively by paragraphs, then sentences, then length.
        """
        text = text.strip()
        if not text:
            return []

        if len(text) <= self.chunk_size:
            return [text]

        # Split into paragraphs
        paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
        chunks = []
        current_chunk = ""

        for p in paragraphs:
            if len(current_chunk) + len(p) + 2 <= self.chunk_size:
                current_chunk = f"{current_chunk}\n\n{p}".strip()
            else:
                if current_chunk:
                    chunks.append(current_chunk)
                
                # If a single paragraph is larger than chunk_size, split by sentences
                if len(p) > self.chunk_size:
                    sentences = re.split(r'(?<=[.?!])\s+', p)
                    sub_chunk = ""
                    for s in sentences:
                        if len(sub_chunk) + len(s) + 1 <= self.chunk_size:
                            sub_chunk = f"{sub_chunk} {s}".strip()
                        else:
                            if sub_chunk:
                                chunks.append(sub_chunk)
                            sub_chunk = s
                    if sub_chunk:
                        current_chunk = sub_chunk
                else:
                    current_chunk = p

        if current_chunk:
            chunks.append(current_chunk)

        return chunks

    def create_chunks_from_pdf(self, document_id: str, pages_data: list[dict]) -> list[dict]:
        """
        Turns extracted PDF pages into metadata-rich chunks.
        """
        chunks = []
        for page_data in pages_data:
            page_num = page_data["page"]
            text = page_data["text"]

            # Also incorporate any detected tables
            table_texts = []
            for table in page_data.get("tables", []):
                rows_str = [" | ".join([str(c) if c is not None else "" for c in row]) for row in table]
                table_texts.append("[Table]:\n" + "\n".join(rows_str))
            
            combined_text = text
            if table_texts:
                combined_text += "\n\n" + "\n\n".join(table_texts)

            split_pieces = self.split_text(combined_text)
            for idx, piece in enumerate(split_pieces):
                chunks.append({
                    "id": f"chunk-{uuid.uuid4().hex[:12]}",
                    "document_id": document_id,
                    "page_number": page_num,
                    "sheet_name": None,
                    "cell_range": None,
                    "section": f"Page {page_num} Part {idx+1}",
                    "chunk_text": piece.strip(),
                    "token_count": len(piece.split())
                })
        return chunks

    def create_chunks_from_excel(self, document_id: str, sheets_data: list[dict]) -> list[dict]:
        """
        Turns extracted Excel sheets into metadata-rich chunks.
        """
        chunks = []
        for s_data in sheets_data:
            sheet_name = s_data["sheet_name"]
            cell_range = s_data["cell_range"]
            text = s_data["text"]

            split_pieces = self.split_text(text)
            for idx, piece in enumerate(split_pieces):
                chunks.append({
                    "id": f"chunk-{uuid.uuid4().hex[:12]}",
                    "document_id": document_id,
                    "page_number": None,
                    "sheet_name": sheet_name,
                    "cell_range": cell_range,
                    "section": f"Sheet {sheet_name} (Range {cell_range}) Part {idx+1}",
                    "chunk_text": piece.strip(),
                    "token_count": len(piece.split())
                })
        return chunks

    def create_chunks_from_email(self, document_id: str, email_data: dict) -> list[dict]:
        """
        Turns parsed email into metadata-rich chunks.
        """
        chunks = []
        text = email_data["formatted_text"]
        split_pieces = self.split_text(text)
        for idx, piece in enumerate(split_pieces):
            chunks.append({
                "id": f"chunk-{uuid.uuid4().hex[:12]}",
                "document_id": document_id,
                "page_number": 1,
                "sheet_name": None,
                "cell_range": None,
                "section": f"Email: {email_data.get('subject', 'Message')[:40]} Part {idx+1}",
                "chunk_text": piece.strip(),
                "token_count": len(piece.split())
            })
        return chunks
