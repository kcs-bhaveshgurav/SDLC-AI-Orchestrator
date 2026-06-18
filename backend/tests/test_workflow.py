import uuid
from unittest.mock import AsyncMock, patch

import pytest
import pytest_asyncio
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.core.security import get_password_hash
from app.db.session import Base, get_db
from app.models import Permission, Project, Requirement, RequirementSource, Role, User
from app.services.ai.providers import AIResponse
from app.services.ai.workflow_engine import WorkflowEngine
from app.services.export_service import ExportService

TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"


@pytest_asyncio.fixture
async def workflow_db():
    engine = create_async_engine(TEST_DATABASE_URL, echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    async with session_factory() as session:
        role = Role(name="admin", description="Admin")
        session.add(role)
        await session.flush()
        user = User(
            email="workflow@test.com",
            full_name="Workflow User",
            hashed_password=get_password_hash("pass12345"),
            role_id=role.id,
        )
        session.add(user)
        await session.flush()
        project = Project(name="Workflow Project", created_by=user.id)
        session.add(project)
        await session.flush()
        requirement = Requirement(
            project_id=project.id,
            version=1,
            title="Initial Req",
            content="Build a task management system with user auth and dashboards.",
            source_type=RequirementSource.TEXT,
            created_by=user.id,
            is_current=True,
        )
        session.add(requirement)
        await session.commit()
        yield session, user, project

    await engine.dispose()


@pytest.mark.asyncio
async def test_workflow_analyze_requirements(workflow_db):
    db, user, project = workflow_db
    mock_response = AIResponse(content="# Analysis\n\n## Objectives\n- R-001: Build system", provider="openai")

    with patch("app.services.ai.workflow_engine.get_ai_provider") as mock_provider:
        mock_provider.return_value.generate = AsyncMock(return_value=mock_response)
        engine = WorkflowEngine(db)
        generation = await engine.analyze_requirements(project.id, user.id)
        await db.commit()

    assert generation.status.value == "completed"
    assert generation.output_content is not None


@pytest.mark.asyncio
async def test_workflow_generate_brd(workflow_db):
    db, user, project = workflow_db
    analysis = AIResponse(content="# Analysis\n\nR-001: Core feature", provider="openai")
    brd = AIResponse(content="# BRD\n\n## Executive Summary\nBusiness doc", provider="openai")

    with patch("app.services.ai.workflow_engine.get_ai_provider") as mock_provider:
        mock_provider.return_value.generate = AsyncMock(side_effect=[analysis, brd])
        engine = WorkflowEngine(db)
        await engine.analyze_requirements(project.id, user.id)
        generation = await engine.generate_brd(project.id, user.id)
        await db.commit()

    assert generation.status.value == "completed"


@pytest.mark.asyncio
async def test_workflow_user_stories_json(workflow_db):
    db, user, project = workflow_db
    stories_json = AIResponse(
        content='[{"story_id":"US-001","epic":"Auth","title":"Login","as_a":"user","i_want":"to login","so_that":"I access the app","acceptance_criteria":["Valid login"],"story_points":3,"priority":"high","prd_feature_id":"F-001"}]',
        provider="openai",
    )

    with patch("app.services.ai.workflow_engine.get_ai_provider") as mock_provider:
        mock_provider.return_value.generate = AsyncMock(return_value=stories_json)
        engine = WorkflowEngine(db)
        from app.models import Document, DocumentType, DocumentVersion

        doc = Document(project_id=project.id, document_type=DocumentType.PRD, title="PRD", current_version=1)
        db.add(doc)
        await db.flush()
        db.add(DocumentVersion(document_id=doc.id, version=1, content="# PRD", generated_by=user.id))
        await db.flush()
        generation = await engine.generate_user_stories(project.id, user.id)
        await db.commit()

    assert generation.status.value == "completed"


def test_export_save_all_formats(tmp_path, monkeypatch):
    monkeypatch.setattr("app.services.export_service.settings.UPLOAD_DIR", str(tmp_path))
    service = ExportService()
    for fmt in ("markdown", "pdf", "docx"):
        filepath, filename = service.save_export(f"# Doc\n\nContent for {fmt}", "report", fmt)
        assert filepath
        assert filename.endswith(f".{fmt if fmt != 'markdown' else 'md'}")


def test_export_invalid_format(tmp_path, monkeypatch):
    monkeypatch.setattr("app.services.export_service.settings.UPLOAD_DIR", str(tmp_path))
    service = ExportService()
    with pytest.raises(ValueError, match="Unsupported"):
        service.save_export("content", "report", "invalid")
