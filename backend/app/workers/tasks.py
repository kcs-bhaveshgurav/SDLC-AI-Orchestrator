import asyncio
import uuid

from app.workers.celery_app import celery_app


@celery_app.task(name="app.workers.tasks.run_generation_task", bind=True, max_retries=2)
def run_generation_task(
    self, project_id: str, user_id: str, workflow_type: str, provider: str | None, model: str | None
):
    return asyncio.get_event_loop().run_until_complete(
        _async_run_generation(project_id, user_id, workflow_type, provider, model)
    )


async def _async_run_generation(
    project_id: str, user_id: str, workflow_type: str, provider: str | None, model: str | None
) -> dict:
    from app.db.session import AsyncSessionLocal
    from app.services.ai.workflow_engine import WorkflowEngine

    async with AsyncSessionLocal() as db:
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
            raise ValueError(f"Unknown workflow type: {workflow_type}")

        generation = await handler(uuid.UUID(project_id), uuid.UUID(user_id), provider, model)
        await db.commit()
        return {
            "id": str(generation.id),
            "status": generation.status.value,
            "output_content": generation.output_content,
        }
