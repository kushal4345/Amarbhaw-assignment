import email
from email import policy
from pathlib import Path
import re

class EmailParser:
    def extract(self, file_path: str) -> dict:
        """
        Extracts content and headers from an email (.eml or text) file.
        Returns:
        {
            "subject": str,
            "sender": str,
            "recipients": str,
            "date": str,
            "body": str,
            "formatted_text": str
        }
        """
        path = Path(file_path)
        with open(path, "rb") as f:
            msg = email.message_from_binary_file(f, policy=policy.default)

        subject = msg.get("Subject", "No Subject")
        sender = msg.get("From", "Unknown Sender")
        recipients = msg.get("To", "Unknown Recipient")
        date = msg.get("Date", "Unknown Date")

        body_parts = []
        if msg.is_multipart():
            for part in msg.walk():
                content_type = part.get_content_type()
                if content_type == "text/plain":
                    try:
                        body_parts.append(part.get_content())
                    except Exception:
                        pass
                elif content_type == "text/html" and not body_parts:
                    # fallback to html if plain text not found
                    try:
                        raw_html = part.get_content()
                        # Simple tag strip
                        clean_text = "".join([line.strip() for line in raw_html.splitlines() if line.strip()])
                        body_parts.append(clean_text)
                    except Exception:
                        pass
        else:
            try:
                body_parts.append(msg.get_content())
            except Exception:
                body_parts.append(str(msg.get_payload()))

        body_text = "\n\n".join(body_parts).strip()

        formatted_text = (
            f"=== Email Message ===\n"
            f"Subject: {subject}\n"
            f"From: {sender}\n"
            f"To: {recipients}\n"
            f"Date: {date}\n"
            f"----------------------------------------\n"
            f"{body_text}"
        )

        return {
            "subject": subject,
            "sender": sender,
            "recipients": recipients,
            "date": date,
            "body": body_text,
            "formatted_text": formatted_text
        }
