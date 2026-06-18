import uuid
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address
from sqlalchemy import select

from app.api.v1.router import api_router
from app.core.config import settings
from app.core.permissions import PERMISSIONS, ROLE_PERMISSIONS
from app.db.session import AsyncSessionLocal, engine
from app.models import Permission, Role

limiter = Limiter(key_func=get_remote_address, default_limits=[f"{settings.RATE_LIMIT_PER_MINUTE}/minute"])


@asynccontextmanager
async def lifespan(app: FastAPI):
    await _seed_roles_and_permissions()
    yield
    await engine.dispose()


async def _seed_roles_and_permissions():
    async with AsyncSessionLocal() as db:
        for role_name, perms in ROLE_PERMISSIONS.items():
            result = await db.execute(select(Role).where(Role.name == role_name))
            role = result.scalar_one_or_none()
            if not role:
                role = Role(name=role_name, description=f"{role_name.replace('_', ' ').title()} role")
                db.add(role)
                await db.flush()

            for perm_name in perms:
                existing = await db.execute(
                    select(Permission).where(Permission.role_id == role.id, Permission.name == perm_name)
                )
                if not existing.scalar_one_or_none():
                    db.add(
                        Permission(
                            role_id=role.id,
                            name=perm_name,
                            description=PERMISSIONS.get(perm_name, perm_name),
                        )
                    )
        await db.commit()


def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.APP_NAME,
        description="AI-powered SDLC workflow orchestration platform",
        version="1.0.0",
        lifespan=lifespan,
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
    )

    app.state.limiter = limiter
    app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.middleware("http")
    async def security_headers_middleware(request: Request, call_next):
        response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
        response.headers["Content-Security-Policy"] = "default-src 'self'"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        return response

    app.include_router(api_router, prefix=settings.API_V1_PREFIX)

    @app.get("/health")
    @limiter.limit("30/minute")
    async def health(request: Request):
        return {"status": "healthy", "app": settings.APP_NAME}

    return app


app = create_app()
