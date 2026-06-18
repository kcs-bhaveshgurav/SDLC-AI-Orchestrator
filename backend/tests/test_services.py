import pytest

from app.services.export_service import ExportService


def test_export_markdown():
    service = ExportService()
    name, data, content_type = service.export_markdown("# Title\n\nContent", "test")
    assert name == "test.md"
    assert b"# Title" in data
    assert content_type == "text/markdown"


def test_export_pdf():
    service = ExportService()
    name, data, content_type = service.export_pdf("# Title\n\nContent line", "test")
    assert name == "test.pdf"
    assert len(data) > 0
    assert content_type == "application/pdf"


def test_export_docx():
    service = ExportService()
    name, data, content_type = service.export_docx("## Section\n\nParagraph", "test")
    assert name == "test.docx"
    assert len(data) > 0


def test_parse_json_with_fences():
    from app.services.ai.workflow_engine import _parse_json_content

    content = '```json\n[{"story_id": "US-001"}]\n```'
    result = _parse_json_content(content)
    assert result[0]["story_id"] == "US-001"


def test_ai_provider_unknown():
    from app.services.ai.providers import get_ai_provider

    with pytest.raises(ValueError, match="Unsupported"):
        get_ai_provider("invalid")
