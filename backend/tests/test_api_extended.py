import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.core.security import get_password_hash
from app.db.session import Base, get_db
from app.main import app
from app.models import Permission, Project, Requirement, RequirementSource, Role, User

TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"


@pytest_asyncio.fixture
async def api_client():
    engine = create_async_engine(TEST_DATABASE_URL, echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async with session_factory() as session:
        admin = Role(name="admin", description="Admin")
        ba = Role(name="business_analyst", description="BA")
        session.add_all([admin, ba])
        await session.flush()
        perms = [
            "projects:create", "projects:read", "projects:update", "projects:delete",
            "projects:archive", "requirements:create", "requirements:read",
            "workflow:generate", "documents:read", "documents:export",
        ]
        for perm in perms:
            session.add(Permission(role_id=admin.id, name=perm))
        user = User(
            email="admin@test.com",
            full_name="Admin User",
            hashed_password=get_password_hash("adminpass123"),
            role_id=admin.id,
        )
        session.add(user)
        await session.commit()

        async def override_get_db():
            yield session

        app.dependency_overrides[get_db] = override_get_db
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            login = await client.post("/api/v1/auth/login", json={"email": "admin@test.com", "password": "adminpass123"})
            token = login.json()["access_token"]
            headers = {"Authorization": f"Bearer {token}"}
            yield client, headers, session, user

        app.dependency_overrides.clear()
    await engine.dispose()


@pytest.mark.asyncio
async def test_auth_me(api_client):
    client, headers, _, _ = api_client
    response = await client.get("/api/v1/auth/me", headers=headers)
    assert response.status_code == 200
    assert response.json()["email"] == "admin@test.com"


@pytest.mark.asyncio
async def test_list_and_get_project(api_client):
    client, headers, session, user = api_client
    project = Project(name="List Test", created_by=user.id)
    session.add(project)
    await session.commit()

    response = await client.get("/api/v1/projects", headers=headers)
    assert response.status_code == 200
    assert response.json()["total"] >= 1

    response = await client.get(f"/api/v1/projects/{project.id}", headers=headers)
    assert response.status_code == 200
    assert response.json()["name"] == "List Test"


@pytest.mark.asyncio
async def test_create_requirement(api_client):
    client, headers, session, user = api_client
    project = Project(name="Req Test", created_by=user.id)
    session.add(project)
    await session.commit()

    response = await client.post(
        f"/api/v1/projects/{project.id}/requirements",
        json={"title": "Req 1", "content": "System shall support login", "source_type": "text"},
        headers=headers,
    )
    assert response.status_code == 201
    assert response.json()["version"] == 1


@pytest.mark.asyncio
async def test_archive_and_delete_project(api_client):
    client, headers, session, user = api_client
    project = Project(name="Archive Test", created_by=user.id)
    session.add(project)
    await session.commit()

    response = await client.post(f"/api/v1/projects/{project.id}/archive", headers=headers)
    assert response.status_code == 200
    assert response.json()["status"] == "archived"

    response = await client.delete(f"/api/v1/projects/{project.id}", headers=headers)
    assert response.status_code == 200
