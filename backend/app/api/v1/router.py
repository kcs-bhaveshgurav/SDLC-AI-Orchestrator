from fastapi import APIRouter

from app.api.v1 import auth, projects, workflow

api_router = APIRouter()
api_router.include_router(auth.router)
api_router.include_router(projects.router)
api_router.include_router(workflow.router)
api_router.include_router(workflow.export_router)
