import json
import re
import time
import uuid
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.config import settings
from app.core.sanitizer import sanitize_prompt_input
from app.models import (
    AIGeneration,
    Document,
    DocumentType,
    DocumentVersion,
    GenerationStatus,
    Project,
    Requirement,
    TestCase,
    TraceabilityLink,
    UserStory,
)
from app.services.ai.prompts import (
    BRD_GENERATOR_SYSTEM,
    DEV_PROMPT_GENERATOR_SYSTEM,
    PRD_GENERATOR_SYSTEM,
    QA_TEST_CASE_GENERATOR_SYSTEM,
    REQUIREMENT_ANALYZER_SYSTEM,
    USER_STORY_GENERATOR_SYSTEM,
)
from app.services.ai.providers import get_ai_provider


def _parse_json_content(content: str) -> list | dict:
    cleaned = content.strip()
    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```(?:json)?\n?", "", cleaned)
        cleaned = re.sub(r"\n?```$", "", cleaned)
    return json.loads(cleaned)


async def _get_current_requirement(db: AsyncSession, project_id: uuid.UUID) -> Requirement | None:
    result = await db.execute(
        select(Requirement)
        .where(Requirement.project_id == project_id, Requirement.is_current.is_(True))
        .order_by(Requirement.version.desc())
    )
    return result.scalar_one_or_none()


async def _get_document_content(db: AsyncSession, project_id: uuid.UUID, doc_type: DocumentType) -> str | None:
    result = await db.execute(
        select(Document)
        .options(selectinload(Document.versions))
        .where(Document.project_id == project_id, Document.document_type == doc_type)
    )
    doc = result.scalar_one_or_none()
    if not doc or not doc.versions:
        return None
    latest = max(doc.versions, key=lambda v: v.version)
    return latest.content


async def _save_document(
    db: AsyncSession,
    *,
    project_id: uuid.UUID,
    doc_type: DocumentType,
    title: str,
    content: str,
    user_id: uuid.UUID,
    generation_id: uuid.UUID,
    metadata: dict | None = None,
) -> DocumentVersion:
    result = await db.execute(
        select(Document).where(Document.project_id == project_id, Document.document_type == doc_type)
    )
    doc = result.scalar_one_or_none()
    if doc is None:
        doc = Document(project_id=project_id, document_type=doc_type, title=title, current_version=1)
        db.add(doc)
        await db.flush()
        version_num = 1
    else:
        version_num = doc.current_version + 1
        doc.current_version = version_num
        doc.updated_at = datetime.now(timezone.utc)

    version = DocumentVersion(
        document_id=doc.id,
        version=version_num,
        content=content,
        metadata_json=metadata,
        generated_by=user_id,
        ai_generation_id=generation_id,
    )
    db.add(version)
    await db.flush()
    return version


async def _create_traceability(
    db: AsyncSession,
    *,
    project_id: uuid.UUID,
    source_type: str,
    source_id: str,
    target_type: str,
    target_id: str,
    metadata: dict | None = None,
) -> None:
    link = TraceabilityLink(
        project_id=project_id,
        source_type=source_type,
        source_id=source_id,
        target_type=target_type,
        target_id=target_id,
        metadata_json=metadata,
    )
    db.add(link)


class WorkflowEngine:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def _run_generation(
        self,
        *,
        project_id: uuid.UUID,
        user_id: uuid.UUID,
        generation_type: DocumentType,
        system_prompt: str,
        user_prompt: str,
        provider: str | None = None,
        model: str | None = None,
    ) -> AIGeneration:
        start = time.time()
        generation = AIGeneration(
            project_id=project_id,
            generation_type=generation_type,
            status=GenerationStatus.PROCESSING,
            provider=provider or settings.DEFAULT_AI_PROVIDER,
            model=model or settings.DEFAULT_AI_MODEL,
            input_context={"user_prompt_length": len(user_prompt)},
            created_by=user_id,
        )
        self.db.add(generation)
        await self.db.flush()

        try:
            ai = get_ai_provider(provider)
            response = await ai.generate(system_prompt, user_prompt, model)
            generation.output_content = response.content
            generation.tokens_used = response.tokens_used
            generation.status = GenerationStatus.COMPLETED
            generation.completed_at = datetime.now(timezone.utc)
        except Exception as exc:
            generation.status = GenerationStatus.FAILED
            generation.error_message = str(exc)
            generation.completed_at = datetime.now(timezone.utc)
        finally:
            generation.duration_ms = int((time.time() - start) * 1000)
            await self.db.flush()

        return generation

    async def analyze_requirements(
        self, project_id: uuid.UUID, user_id: uuid.UUID, provider: str | None = None, model: str | None = None
    ) -> AIGeneration:
        requirement = await _get_current_requirement(self.db, project_id)
        if not requirement:
            raise ValueError("No current requirement found for project")

        user_prompt = sanitize_prompt_input(
            f"Project Requirements:\n\nTitle: {requirement.title}\n\n{requirement.content}"
        )
        generation = await self._run_generation(
            project_id=project_id,
            user_id=user_id,
            generation_type=DocumentType.REQUIREMENT_ANALYSIS,
            system_prompt=REQUIREMENT_ANALYZER_SYSTEM,
            user_prompt=user_prompt,
            provider=provider,
            model=model,
        )

        if generation.status == GenerationStatus.COMPLETED and generation.output_content:
            await _save_document(
                self.db,
                project_id=project_id,
                doc_type=DocumentType.REQUIREMENT_ANALYSIS,
                title="Requirement Analysis",
                content=generation.output_content,
                user_id=user_id,
                generation_id=generation.id,
            )
            await _create_traceability(
                self.db,
                project_id=project_id,
                source_type="requirement",
                source_id=str(requirement.id),
                target_type="requirement_analysis",
                target_id="RA-001",
            )
        return generation

    async def generate_brd(
        self, project_id: uuid.UUID, user_id: uuid.UUID, provider: str | None = None, model: str | None = None
    ) -> AIGeneration:
        analysis = await _get_document_content(self.db, project_id, DocumentType.REQUIREMENT_ANALYSIS)
        if not analysis:
            await self.analyze_requirements(project_id, user_id, provider, model)
            analysis = await _get_document_content(self.db, project_id, DocumentType.REQUIREMENT_ANALYSIS)
        if not analysis:
            raise ValueError("Requirement analysis required before BRD generation")

        user_prompt = sanitize_prompt_input(f"Requirement Analysis:\n\n{analysis}")
        generation = await self._run_generation(
            project_id=project_id,
            user_id=user_id,
            generation_type=DocumentType.BRD,
            system_prompt=BRD_GENERATOR_SYSTEM,
            user_prompt=user_prompt,
            provider=provider,
            model=model,
        )

        if generation.status == GenerationStatus.COMPLETED and generation.output_content:
            await _save_document(
                self.db,
                project_id=project_id,
                doc_type=DocumentType.BRD,
                title="Business Requirements Document",
                content=generation.output_content,
                user_id=user_id,
                generation_id=generation.id,
            )
            await _create_traceability(
                self.db,
                project_id=project_id,
                source_type="requirement_analysis",
                source_id="RA-001",
                target_type="brd",
                target_id="BRD-001",
            )
        return generation

    async def generate_prd(
        self, project_id: uuid.UUID, user_id: uuid.UUID, provider: str | None = None, model: str | None = None
    ) -> AIGeneration:
        brd = await _get_document_content(self.db, project_id, DocumentType.BRD)
        if not brd:
            raise ValueError("BRD required before PRD generation")

        user_prompt = sanitize_prompt_input(f"Business Requirements Document:\n\n{brd}")
        generation = await self._run_generation(
            project_id=project_id,
            user_id=user_id,
            generation_type=DocumentType.PRD,
            system_prompt=PRD_GENERATOR_SYSTEM,
            user_prompt=user_prompt,
            provider=provider,
            model=model,
        )

        if generation.status == GenerationStatus.COMPLETED and generation.output_content:
            await _save_document(
                self.db,
                project_id=project_id,
                doc_type=DocumentType.PRD,
                title="Product Requirements Document",
                content=generation.output_content,
                user_id=user_id,
                generation_id=generation.id,
            )
            await _create_traceability(
                self.db,
                project_id=project_id,
                source_type="brd",
                source_id="BRD-001",
                target_type="prd",
                target_id="PRD-001",
            )
        return generation

    async def generate_user_stories(
        self, project_id: uuid.UUID, user_id: uuid.UUID, provider: str | None = None, model: str | None = None
    ) -> AIGeneration:
        prd = await _get_document_content(self.db, project_id, DocumentType.PRD)
        if not prd:
            raise ValueError("PRD required before user story generation")

        user_prompt = sanitize_prompt_input(f"Product Requirements Document:\n\n{prd}")
        generation = await self._run_generation(
            project_id=project_id,
            user_id=user_id,
            generation_type=DocumentType.USER_STORY,
            system_prompt=USER_STORY_GENERATOR_SYSTEM,
            user_prompt=user_prompt,
            provider=provider,
            model=model,
        )

        if generation.status == GenerationStatus.COMPLETED and generation.output_content:
            stories_data = _parse_json_content(generation.output_content)
            if isinstance(stories_data, dict):
                stories_data = stories_data.get("stories", [stories_data])

            doc_version = await _save_document(
                self.db,
                project_id=project_id,
                doc_type=DocumentType.USER_STORY,
                title="User Stories",
                content=generation.output_content,
                user_id=user_id,
                generation_id=generation.id,
                metadata={"count": len(stories_data)},
            )

            for story in stories_data:
                us = UserStory(
                    project_id=project_id,
                    story_id=story.get("story_id", f"US-{uuid.uuid4().hex[:6]}"),
                    epic=story.get("epic", "General"),
                    title=story.get("title", "Untitled Story"),
                    as_a=story.get("as_a", "user"),
                    i_want=story.get("i_want", ""),
                    so_that=story.get("so_that", ""),
                    acceptance_criteria="\n".join(story.get("acceptance_criteria", []))
                    if isinstance(story.get("acceptance_criteria"), list)
                    else str(story.get("acceptance_criteria", "")),
                    story_points=story.get("story_points"),
                    priority=story.get("priority"),
                    document_version_id=doc_version.id,
                )
                self.db.add(us)
                await _create_traceability(
                    self.db,
                    project_id=project_id,
                    source_type="prd",
                    source_id=story.get("prd_feature_id", "F-001"),
                    target_type="user_story",
                    target_id=us.story_id,
                )
        return generation

    async def generate_dev_prompts(
        self, project_id: uuid.UUID, user_id: uuid.UUID, provider: str | None = None, model: str | None = None
    ) -> AIGeneration:
        prd = await _get_document_content(self.db, project_id, DocumentType.PRD)
        if not prd:
            raise ValueError("PRD required before developer prompt generation")

        result = await self.db.execute(select(UserStory).where(UserStory.project_id == project_id))
        stories = result.scalars().all()
        stories_text = json.dumps(
            [{"id": s.story_id, "title": s.title, "as_a": s.as_a, "i_want": s.i_want} for s in stories],
            indent=2,
        )

        project_result = await self.db.execute(select(Project).where(Project.id == project_id))
        project = project_result.scalar_one()
        user_prompt = sanitize_prompt_input(
            f"Technology Stack: {project.technology_stack or 'Not specified'}\n\n"
            f"PRD:\n{prd}\n\nUser Stories:\n{stories_text}"
        )
        generation = await self._run_generation(
            project_id=project_id,
            user_id=user_id,
            generation_type=DocumentType.DEV_PROMPT,
            system_prompt=DEV_PROMPT_GENERATOR_SYSTEM,
            user_prompt=user_prompt,
            provider=provider,
            model=model,
        )

        if generation.status == GenerationStatus.COMPLETED and generation.output_content:
            await _save_document(
                self.db,
                project_id=project_id,
                doc_type=DocumentType.DEV_PROMPT,
                title="Developer Prompts",
                content=generation.output_content,
                user_id=user_id,
                generation_id=generation.id,
            )
        return generation

    async def generate_test_cases(
        self, project_id: uuid.UUID, user_id: uuid.UUID, provider: str | None = None, model: str | None = None
    ) -> AIGeneration:
        prd = await _get_document_content(self.db, project_id, DocumentType.PRD)
        result = await self.db.execute(select(UserStory).where(UserStory.project_id == project_id))
        stories = result.scalars().all()
        if not prd or not stories:
            raise ValueError("PRD and user stories required before test case generation")

        stories_text = json.dumps([{"id": s.story_id, "title": s.title} for s in stories], indent=2)
        user_prompt = sanitize_prompt_input(f"PRD:\n{prd}\n\nUser Stories:\n{stories_text}")
        generation = await self._run_generation(
            project_id=project_id,
            user_id=user_id,
            generation_type=DocumentType.TEST_CASE,
            system_prompt=QA_TEST_CASE_GENERATOR_SYSTEM,
            user_prompt=user_prompt,
            provider=provider,
            model=model,
        )

        if generation.status == GenerationStatus.COMPLETED and generation.output_content:
            tests_data = _parse_json_content(generation.output_content)
            if isinstance(tests_data, dict):
                tests_data = tests_data.get("test_cases", [tests_data])

            doc_version = await _save_document(
                self.db,
                project_id=project_id,
                doc_type=DocumentType.TEST_CASE,
                title="QA Test Cases",
                content=generation.output_content,
                user_id=user_id,
                generation_id=generation.id,
                metadata={"count": len(tests_data)},
            )

            for tc in tests_data:
                steps = tc.get("steps", [])
                steps_text = "\n".join(f"{i + 1}. {s}" for i, s in enumerate(steps)) if isinstance(steps, list) else str(steps)
                test = TestCase(
                    project_id=project_id,
                    test_id=tc.get("test_id", f"TC-{uuid.uuid4().hex[:6]}"),
                    category=tc.get("category", "functional"),
                    subcategory=tc.get("subcategory"),
                    title=tc.get("title", "Untitled Test"),
                    description=tc.get("description", ""),
                    preconditions=tc.get("preconditions"),
                    steps=steps_text,
                    expected_result=tc.get("expected_result", ""),
                    priority=tc.get("priority"),
                    related_story_id=tc.get("related_story_id"),
                    document_version_id=doc_version.id,
                )
                self.db.add(test)
                if tc.get("related_story_id"):
                    await _create_traceability(
                        self.db,
                        project_id=project_id,
                        source_type="user_story",
                        source_id=tc["related_story_id"],
                        target_type="test_case",
                        target_id=test.test_id,
                    )
        return generation
