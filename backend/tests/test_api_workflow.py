import uuid
from unittest.mock import AsyncMock, patch

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.core.security import create_refresh_token, get_password_hash
from app.db.session import Base, get_db
from app.main import app
from app.models import Document, DocumentType, DocumentVersion, GenerationStatus, Permission, Project, Requirement, RequirementSource, Role, User
from app.services.ai.providers import AIResponse

TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"


@pytest_asyncio.fixture
async def workflow_client():
    engine = create_async_engine(TEST_DATABASE_URL, echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    async with session_factory() as session:
        role = Role(name="admin", description="Admin")
        session.add(role)
        await session.flush()
        for perm in ["projects:read", "workflow:generate", "documents:read", "documents:export"]:
            session.add(Permission(role_id=role.id, name=perm))
        user = User(
            email="gen@test.com",
            full_name="Gen User",
            hashed_password=get_password_hash("genpass123"),
            role_id=role.id,
        )
        session.add(user)
        await session.flush()
        project = Project(name="Gen Project", created_by=user.id, technology_stack="Python, Angular")
        session.add(project)
        await session.flush()
        session.add(
            Requirement(
                project_id=project.id,
                version=1,
                title="Req",
                content="Build app",
                source_type=RequirementSource.TEXT,
                created_by=user.id,
                is_current=True,
            )
        )
        await session.commit()

        async def override_get_db():
            yield session

        app.dependency_overrides[get_db] = override_get_db
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            login = await client.post("/api/v1/auth/login", json={"email": "gen@test.com", "password": "genpass123"})
            headers = {"Authorization": f"Bearer {login.json()['access_token']}"}
            yield client, headers, project

        app.dependency_overrides.clear()
    await engine.dispose()


@pytest.mark.asyncio
async def test_generate_brd_endpoint(workflow_client):
    client, headers, project = workflow_client
    mock_response = AIResponse(content="# BRD\n\nExecutive Summary", provider="openai")

    with patch("app.services.ai.workflow_engine.get_ai_provider") as mock_provider:
        mock_provider.return_value.generate = AsyncMock(return_value=mock_response)
        response = await client.post(
            "/api/v1/generate/brd",
            json={"project_id": str(project.id)},
            headers=headers,
        )

    assert response.status_code == 200
    assert response.json()["status"] == GenerationStatus.COMPLETED.value


@pytest.mark.asyncio
async def test_refresh_token():
    engine = create_async_engine(TEST_DATABASE_URL, echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    async with session_factory() as session:
        role = Role(name="admin", description="Admin")
        session.add(role)
        await session.flush()
        user = User(
            email="refresh@test.com",
            full_name="Refresh User",
            hashed_password=get_password_hash("refreshpass1"),
            role_id=role.id,
        )
        session.add(user)
        await session.commit()

        async def override_get_db():
            yield session

        app.dependency_overrides[get_db] = override_get_db
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            refresh = create_refresh_token(user.id)
            response = await client.post("/api/v1/auth/refresh", json={"refresh_token": refresh})
            assert response.status_code == 200
            assert "access_token" in response.json()

        app.dependency_overrides.clear()
    await engine.dispose()


@pytest.mark.asyncio
async def test_unauthorized_access():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/api/v1/projects")
        assert response.status_code == 401
