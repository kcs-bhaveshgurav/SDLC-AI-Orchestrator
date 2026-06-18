import io
import os
import uuid
from pathlib import Path

from docx import Document as DocxDocument
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer

from app.core.config import settings


class ExportService:
    def __init__(self):
        self.export_dir = Path(settings.UPLOAD_DIR) / "exports"
        self.export_dir.mkdir(parents=True, exist_ok=True)

    def export_markdown(self, content: str, filename: str) -> tuple[str, bytes, str]:
        safe_name = f"{filename}.md"
        data = content.encode("utf-8")
        return safe_name, data, "text/markdown"

    def export_pdf(self, content: str, filename: str) -> tuple[str, bytes, str]:
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=letter)
        styles = getSampleStyleSheet()
        story = []
        for line in content.split("\n"):
            if line.startswith("# "):
                story.append(Paragraph(line[2:], styles["Heading1"]))
            elif line.startswith("## "):
                story.append(Paragraph(line[3:], styles["Heading2"]))
            elif line.strip():
                story.append(Paragraph(line, styles["Normal"]))
            story.append(Spacer(1, 6))
        doc.build(story)
        safe_name = f"{filename}.pdf"
        return safe_name, buffer.getvalue(), "application/pdf"

    def export_docx(self, content: str, filename: str) -> tuple[str, bytes, str]:
        doc = DocxDocument()
        for line in content.split("\n"):
            if line.startswith("# "):
                doc.add_heading(line[2:], level=1)
            elif line.startswith("## "):
                doc.add_heading(line[3:], level=2)
            elif line.startswith("### "):
                doc.add_heading(line[4:], level=3)
            elif line.strip():
                doc.add_paragraph(line)
        buffer = io.BytesIO()
        doc.save(buffer)
        safe_name = f"{filename}.docx"
        return (
            safe_name,
            buffer.getvalue(),
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        )

    def save_export(self, content: str, filename: str, fmt: str) -> tuple[str, str]:
        export_id = uuid.uuid4().hex[:12]
        base_name = f"{filename}_{export_id}"

        if fmt == "markdown":
            name, data, _ = self.export_markdown(content, base_name)
        elif fmt == "pdf":
            name, data, _ = self.export_pdf(content, base_name)
        elif fmt == "docx":
            name, data, _ = self.export_docx(content, base_name)
        else:
            raise ValueError(f"Unsupported format: {fmt}")

        filepath = self.export_dir / name
        filepath.write_bytes(data)
        return str(filepath), name
