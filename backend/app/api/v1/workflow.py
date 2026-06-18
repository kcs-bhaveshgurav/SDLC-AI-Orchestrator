from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.responses import FileResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.deps import get_client_ip, require_permission
from app.db.session import get_db
from app.models import Document, DocumentType, User
from app.schemas import ExportRequest, GenerateRequest, GenerationResponse, MessageResponse
from app.services.ai.workflow_engine import WorkflowEngine
from app.services.audit_service import log_audit
from app.services.export_service import ExportService
from app.workers.tasks import run_generation_task

router = APIRouter(tags=["Workflow"])
export_router = APIRouter(prefix="/export", tags=["Export"])


@router.post("/generate/brd", response_model=GenerationResponse)
async def generate_brd(
    data: GenerateRequest,
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("workflow:generate")),
):
    return await _run_workflow(db, data, current_user, "brd", request)


@router.post("/generate/prd", response_model=GenerationResponse)
async def generate_prd(
    data: GenerateRequest,
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("workflow:generate")),
):
    return await _run_workflow(db, data, current_user, "prd", request)


@router.post("/generate/userstories", response_model=GenerationResponse)
async def generate_user_stories(
    data: GenerateRequest,
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("workflow:generate")),
):
    return await _run_workflow(db, data, current_user, "user_stories", request)


@router.post("/generate/devprompt", response_model=GenerationResponse)
async def generate_dev_prompt(
    data: GenerateRequest,
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("workflow:generate")),
):
    return await _run_workflow(db, data, current_user, "dev_prompt", request)


@router.post("/generate/testcases", response_model=GenerationResponse)
async def generate_test_cases(
    data: GenerateRequest,
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("workflow:generate")),
):
    return await _run_workflow(db, data, current_user, "test_cases", request)


@export_router.post("/pdf")
async def export_pdf(
    data: ExportRequest,
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("documents:export")),
):
    return await _export_document(db, data, "pdf", current_user, request)


@export_router.post("/docx")
async def export_docx(
    data: ExportRequest,
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("documents:export")),
):
    return await _export_document(db, data, "docx", current_user, request)


async def _run_workflow(
    db: AsyncSession,
    data: GenerateRequest,
    user: User,
    workflow_type: str,
    request: Request,
) -> GenerationResponse:
    if data.async_mode:
        task = run_generation_task.delay(
            str(data.project_id), str(user.id), workflow_type, data.provider, data.model
        )
        await log_audit(
            db,
            user_id=user.id,
            action=f"workflow.{workflow_type}.queued",
            resource_type="project",
            resource_id=str(data.project_id),
            details={"task_id": task.id},
            ip_address=await get_client_ip(request),
        )
        return GenerationResponse(
            id=task.id,
            project_id=data.project_id,
            generation_type=workflow_type,
            status="pending",
            provider=data.provider or "openai",
            model=data.model or "gpt-4o",
            output_content=None,
            error_message=None,
            created_at=user.created_at,
            completed_at=None,
        )

    engine = WorkflowEngine(db)
    handlers = {
        "brd": engine.generate_brd,
        "prd": engine.generate_prd,
        "user_stories": engine.generate_user_stories,
        "dev_prompt": engine.generate_dev_prompts,
        "test_cases": engine.generate_test_cases,
    }
    handler = handlers.get(workflow_type)
    if not handler:
        raise HTTPException(status_code=400, detail="Invalid workflow type")

    try:
        generation = await handler(data.project_id, user.id, data.provider, data.model)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    await log_audit(
        db,
        user_id=user.id,
        action=f"workflow.{workflow_type}",
        resource_type="ai_generation",
        resource_id=str(generation.id),
        ip_address=await get_client_ip(request),
    )
    return GenerationResponse(
        id=generation.id,
        project_id=generation.project_id,
        generation_type=generation.generation_type.value,
        status=generation.status.value,
        provider=generation.provider,
        model=generation.model,
        output_content=generation.output_content,
        error_message=generation.error_message,
        created_at=generation.created_at,
        completed_at=generation.completed_at,
    )


async def _export_document(
    db: AsyncSession,
    data: ExportRequest,
    fmt: str,
    user: User,
    request: Request,
) -> FileResponse:
    result = await db.execute(
        select(Document)
        .options(selectinload(Document.versions))
        .where(Document.project_id == data.project_id, Document.document_type == DocumentType(data.document_type))
    )
    doc = result.scalar_one_or_none()
    if not doc or not doc.versions:
        raise HTTPException(status_code=404, detail="Document not found")

    latest = max(doc.versions, key=lambda v: v.version)
    export_service = ExportService()
    filepath, filename = export_service.save_export(latest.content, doc.title.replace(" ", "_"), fmt)

    await log_audit(
        db,
        user_id=user.id,
        action=f"export.{fmt}",
        resource_type="document",
        resource_id=str(doc.id),
        ip_address=await get_client_ip(request),
    )
    media_types = {
        "pdf": "application/pdf",
        "docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        "markdown": "text/markdown",
    }
    return FileResponse(filepath, filename=filename, media_type=media_types.get(fmt, "application/octet-stream"))
