import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class TokenRefresh(BaseModel):
    refresh_token: str


class UserBase(BaseModel):
    email: EmailStr
    full_name: str = Field(min_length=1, max_length=255)


class UserCreate(UserBase):
    password: str = Field(min_length=8, max_length=128)


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserResponse(UserBase):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    role: str
    is_active: bool
    created_at: datetime


class ClientInfo(BaseModel):
    client_name: str | None = None
    client_email: EmailStr | None = None
    client_company: str | None = None


class ProjectCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    description: str | None = None
    industry: str | None = None
    technology_stack: str | None = None
    client_name: str | None = None
    client_email: EmailStr | None = None
    client_company: str | None = None


class ProjectUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=255)
    description: str | None = None
    industry: str | None = None
    technology_stack: str | None = None
    client_name: str | None = None
    client_email: EmailStr | None = None
    client_company: str | None = None
    status: str | None = None


class ProjectResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str
    description: str | None
    industry: str | None
    technology_stack: str | None
    client_name: str | None
    client_email: str | None
    client_company: str | None
    status: str
    created_by: uuid.UUID
    created_at: datetime
    updated_at: datetime


class ProjectListResponse(BaseModel):
    items: list[ProjectResponse]
    total: int
    page: int
    page_size: int


class RequirementCreate(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    content: str = Field(min_length=1)
    source_type: str = "text"
    change_summary: str | None = None


class RequirementResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    project_id: uuid.UUID
    version: int
    title: str
    content: str
    source_type: str
    original_filename: str | None
    is_current: bool
    change_summary: str | None
    created_by: uuid.UUID
    created_at: datetime


class GenerateRequest(BaseModel):
    project_id: uuid.UUID
    provider: str | None = None
    model: str | None = None
    async_mode: bool = False


class GenerationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    project_id: uuid.UUID
    generation_type: str
    status: str
    provider: str
    model: str
    output_content: str | None
    error_message: str | None
    created_at: datetime
    completed_at: datetime | None


class DocumentVersionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    document_id: uuid.UUID
    version: int
    content: str
    metadata_json: dict | None
    created_at: datetime


class DocumentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    project_id: uuid.UUID
    document_type: str
    title: str
    current_version: int
    created_at: datetime
    updated_at: datetime
    latest_content: str | None = None


class UserStoryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    story_id: str
    epic: str
    title: str
    as_a: str
    i_want: str
    so_that: str
    acceptance_criteria: str
    story_points: int | None
    priority: str | None


class TestCaseResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    test_id: str
    category: str
    subcategory: str | None
    title: str
    description: str
    preconditions: str | None
    steps: str
    expected_result: str
    priority: str | None
    related_story_id: str | None


class TraceabilityLinkResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    source_type: str
    source_id: str
    target_type: str
    target_id: str
    relationship_type: str
    metadata_json: dict | None


class TraceabilityGraphResponse(BaseModel):
    project_id: uuid.UUID
    links: list[TraceabilityLinkResponse]


class ExportRequest(BaseModel):
    project_id: uuid.UUID
    document_type: str
    format: str = Field(pattern="^(pdf|docx|markdown)$")


class ExportResponse(BaseModel):
    filename: str
    content_type: str
    download_url: str | None = None


class MessageResponse(BaseModel):
    message: str
