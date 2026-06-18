import io
import uuid
from pathlib import Path

from docx import Document as DocxDocument
from fastapi import APIRouter, Depends, File, HTTPException, Request, UploadFile, status
from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_client_ip, get_current_user, require_permission
from app.core.sanitizer import sanitize_text
from app.db.session import get_db
from app.models import Document, DocumentType, Project, ProjectStatus, Requirement, RequirementSource, Role, User
from app.schemas import (
    DocumentResponse,
    MessageResponse,
    ProjectCreate,
    ProjectListResponse,
    ProjectResponse,
    ProjectUpdate,
    RequirementCreate,
    RequirementResponse,
    TraceabilityGraphResponse,
    TraceabilityLinkResponse,
    UserStoryResponse,
    TestCaseResponse,
)
from app.services.audit_service import log_audit

router = APIRouter(prefix="/projects", tags=["Projects"])


@router.post("", response_model=ProjectResponse, status_code=status.HTTP_201_CREATED)
async def create_project(
    data: ProjectCreate,
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("projects:create")),
):
    project = Project(
        name=sanitize_text(data.name),
        description=sanitize_text(data.description) if data.description else None,
        industry=sanitize_text(data.industry) if data.industry else None,
        technology_stack=sanitize_text(data.technology_stack) if data.technology_stack else None,
        client_name=sanitize_text(data.client_name) if data.client_name else None,
        client_email=str(data.client_email) if data.client_email else None,
        client_company=sanitize_text(data.client_company) if data.client_company else None,
        created_by=current_user.id,
    )
    db.add(project)
    await db.flush()
    await log_audit(
        db,
        user_id=current_user.id,
        action="project.create",
        resource_type="project",
        resource_id=str(project.id),
        ip_address=await get_client_ip(request),
        user_agent=request.headers.get("User-Agent"),
    )
    return _project_response(project)


@router.get("", response_model=ProjectListResponse)
async def list_projects(
    search: str | None = None,
    status_filter: str | None = None,
    page: int = 1,
    page_size: int = 20,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("projects:read")),
):
    query = select(Project).where(Project.status != ProjectStatus.DELETED)
    if search:
        pattern = f"%{search}%"
        query = query.where(or_(Project.name.ilike(pattern), Project.description.ilike(pattern)))
    if status_filter:
        try:
            query = query.where(Project.status == ProjectStatus(status_filter))
        except ValueError:
            pass

    count_query = select(func.count()).select_from(query.subquery())
    total = (await db.execute(count_query)).scalar() or 0

    query = query.order_by(Project.created_at.desc()).offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(query)
    projects = result.scalars().all()
    return ProjectListResponse(
        items=[_project_response(p) for p in projects],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get("/{project_id}", response_model=ProjectResponse)
async def get_project(
    project_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("projects:read")),
):
    project = await _get_project(db, project_id)
    return _project_response(project)


@router.put("/{project_id}", response_model=ProjectResponse)
async def update_project(
    project_id: uuid.UUID,
    data: ProjectUpdate,
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("projects:update")),
):
    project = await _get_project(db, project_id)
    if data.name is not None:
        project.name = sanitize_text(data.name)
    if data.description is not None:
        project.description = sanitize_text(data.description)
    if data.industry is not None:
        project.industry = sanitize_text(data.industry)
    if data.technology_stack is not None:
        project.technology_stack = sanitize_text(data.technology_stack)
    if data.client_name is not None:
        project.client_name = sanitize_text(data.client_name)
    if data.client_email is not None:
        project.client_email = str(data.client_email)
    if data.client_company is not None:
        project.client_company = sanitize_text(data.client_company)
    if data.status is not None:
        project.status = ProjectStatus(data.status)
    await log_audit(
        db,
        user_id=current_user.id,
        action="project.update",
        resource_type="project",
        resource_id=str(project_id),
        ip_address=await get_client_ip(request),
    )
    return _project_response(project)


@router.delete("/{project_id}", response_model=MessageResponse)
async def delete_project(
    project_id: uuid.UUID,
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("projects:delete")),
):
    project = await _get_project(db, project_id)
    project.status = ProjectStatus.DELETED
    await log_audit(
        db,
        user_id=current_user.id,
        action="project.delete",
        resource_type="project",
        resource_id=str(project_id),
        ip_address=await get_client_ip(request),
    )
    return MessageResponse(message="Project deleted successfully")


@router.post("/{project_id}/archive", response_model=ProjectResponse)
async def archive_project(
    project_id: uuid.UUID,
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("projects:archive")),
):
    project = await _get_project(db, project_id)
    project.status = ProjectStatus.ARCHIVED
    await log_audit(
        db,
        user_id=current_user.id,
        action="project.archive",
        resource_type="project",
        resource_id=str(project_id),
        ip_address=await get_client_ip(request),
    )
    return _project_response(project)


@router.post("/{project_id}/requirements", response_model=RequirementResponse, status_code=status.HTTP_201_CREATED)
async def create_requirement(
    project_id: uuid.UUID,
    data: RequirementCreate,
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("requirements:create")),
):
    await _get_project(db, project_id)
    result = await db.execute(
        select(func.max(Requirement.version)).where(Requirement.project_id == project_id)
    )
    max_version = result.scalar() or 0

    await db.execute(
        select(Requirement).where(Requirement.project_id == project_id, Requirement.is_current.is_(True))
    )
    current_reqs = (
        await db.execute(select(Requirement).where(Requirement.project_id == project_id, Requirement.is_current.is_(True)))
    ).scalars().all()
    for req in current_reqs:
        req.is_current = False

    requirement = Requirement(
        project_id=project_id,
        version=max_version + 1,
        title=sanitize_text(data.title),
        content=sanitize_text(data.content),
        source_type=RequirementSource(data.source_type),
        change_summary=sanitize_text(data.change_summary) if data.change_summary else None,
        created_by=current_user.id,
        is_current=True,
    )
    db.add(requirement)
    await db.flush()
    await log_audit(
        db,
        user_id=current_user.id,
        action="requirement.create",
        resource_type="requirement",
        resource_id=str(requirement.id),
        details={"version": requirement.version},
        ip_address=await get_client_ip(request),
    )
    return _requirement_response(requirement)


@router.post("/{project_id}/requirements/upload", response_model=RequirementResponse)
async def upload_requirement(
    project_id: uuid.UUID,
    request: Request,
    title: str,
    source_type: str = "upload",
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("requirements:create")),
):
    await _get_project(db, project_id)
    upload_dir = Path("./uploads") / str(project_id)
    upload_dir.mkdir(parents=True, exist_ok=True)
    filepath = upload_dir / (file.filename or "upload.txt")
    content_bytes = await file.read()
    filepath.write_bytes(content_bytes)

    content = _extract_file_content(file.filename or "", content_bytes)
    req_source = source_type if source_type in {s.value for s in RequirementSource} else "upload"

    result = await db.execute(select(func.max(Requirement.version)).where(Requirement.project_id == project_id))
    max_version = result.scalar() or 0
    current_reqs = (
        await db.execute(select(Requirement).where(Requirement.project_id == project_id, Requirement.is_current.is_(True)))
    ).scalars().all()
    for req in current_reqs:
        req.is_current = False

    requirement = Requirement(
        project_id=project_id,
        version=max_version + 1,
        title=sanitize_text(title),
        content=sanitize_text(content),
        source_type=RequirementSource(req_source),
        original_filename=file.filename,
        file_path=str(filepath),
        created_by=current_user.id,
        is_current=True,
    )
    db.add(requirement)
    await db.flush()
    await log_audit(
        db,
        user_id=current_user.id,
        action="requirement.upload",
        resource_type="requirement",
        resource_id=str(requirement.id),
        details={"filename": file.filename},
        ip_address=await get_client_ip(request),
    )
    return _requirement_response(requirement)


@router.get("/{project_id}/requirements", response_model=list[RequirementResponse])
async def list_requirements(
    project_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("requirements:read")),
):
    await _get_project(db, project_id)
    result = await db.execute(
        select(Requirement).where(Requirement.project_id == project_id).order_by(Requirement.version.desc())
    )
    return [_requirement_response(r) for r in result.scalars().all()]


@router.get("/{project_id}/documents/{document_type}", response_model=DocumentResponse)
async def get_document(
    project_id: uuid.UUID,
    document_type: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("documents:read")),
):
    await _get_project(db, project_id)
    result = await db.execute(
        select(Document).where(Document.project_id == project_id, Document.document_type == DocumentType(document_type))
    )
    doc = result.scalar_one_or_none()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    from sqlalchemy.orm import selectinload

    result = await db.execute(
        select(Document).options(selectinload(Document.versions)).where(Document.id == doc.id)
    )
    doc = result.scalar_one()
    latest_content = None
    if doc.versions:
        latest = max(doc.versions, key=lambda v: v.version)
        latest_content = latest.content
    return DocumentResponse(
        id=doc.id,
        project_id=doc.project_id,
        document_type=doc.document_type.value,
        title=doc.title,
        current_version=doc.current_version,
        created_at=doc.created_at,
        updated_at=doc.updated_at,
        latest_content=latest_content,
    )


@router.get("/{project_id}/user-stories", response_model=list[UserStoryResponse])
async def list_user_stories(
    project_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("documents:read")),
):
    await _get_project(db, project_id)
    from app.models import UserStory

    result = await db.execute(select(UserStory).where(UserStory.project_id == project_id))
    return result.scalars().all()


@router.get("/{project_id}/test-cases", response_model=list[TestCaseResponse])
async def list_test_cases(
    project_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("documents:read")),
):
    await _get_project(db, project_id)
    from app.models import TestCase

    result = await db.execute(select(TestCase).where(TestCase.project_id == project_id))
    return result.scalars().all()


@router.get("/{project_id}/traceability", response_model=TraceabilityGraphResponse)
async def get_traceability(
    project_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("documents:read")),
):
    await _get_project(db, project_id)
    from app.models import TraceabilityLink

    result = await db.execute(select(TraceabilityLink).where(TraceabilityLink.project_id == project_id))
    links = result.scalars().all()
    return TraceabilityGraphResponse(
        project_id=project_id,
        links=[TraceabilityLinkResponse.model_validate(link) for link in links],
    )


async def _get_project(db: AsyncSession, project_id: uuid.UUID) -> Project:
    result = await db.execute(select(Project).where(Project.id == project_id, Project.status != ProjectStatus.DELETED))
    project = result.scalar_one_or_none()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    return project


def _project_response(project: Project) -> ProjectResponse:
    return ProjectResponse(
        id=project.id,
        name=project.name,
        description=project.description,
        industry=project.industry,
        technology_stack=project.technology_stack,
        client_name=project.client_name,
        client_email=project.client_email,
        client_company=project.client_company,
        status=project.status.value,
        created_by=project.created_by,
        created_at=project.created_at,
        updated_at=project.updated_at,
    )


def _requirement_response(req: Requirement) -> RequirementResponse:
    return RequirementResponse(
        id=req.id,
        project_id=req.project_id,
        version=req.version,
        title=req.title,
        content=req.content,
        source_type=req.source_type.value,
        original_filename=req.original_filename,
        is_current=req.is_current,
        change_summary=req.change_summary,
        created_by=req.created_by,
        created_at=req.created_at,
    )


def _extract_file_content(filename: str, content_bytes: bytes) -> str:
    ext = Path(filename).suffix.lower()
    if ext in (".txt", ".md"):
        return content_bytes.decode("utf-8", errors="replace")
    if ext == ".pdf":
        from PyPDF2 import PdfReader

        reader = PdfReader(io.BytesIO(content_bytes))
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    if ext == ".docx":
        doc = DocxDocument(io.BytesIO(content_bytes))
        return "\n".join(p.text for p in doc.paragraphs)
    return content_bytes.decode("utf-8", errors="replace")
