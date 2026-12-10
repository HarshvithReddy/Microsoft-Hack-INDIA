"""
KavachAI — Investigation Pydantic Schemas
Mirrors: API_Reference.md §4
"""

<<<<<<< HEAD
from pydantic import BaseModel
from typing import List, Optional
=======
from pydantic import BaseModel, Field
from typing import List, Optional
from app.models.chat import AttachmentItem, UploadResponse
>>>>>>> 3f2aad0720f98c9ec9e0ece4edaeae6fd36f9058


class InvestigationCreate(BaseModel):
    """POST /investigations request body."""
<<<<<<< HEAD
    query: str
    session_id: str
=======
    query: str = Field(min_length=1, max_length=20000)
    session_id: Optional[str] = None
    attachments: Optional[List[AttachmentItem]] = Field(default_factory=list, max_length=20)
>>>>>>> 3f2aad0720f98c9ec9e0ece4edaeae6fd36f9058


class InvestigationCreateResponse(BaseModel):
    """POST /investigations response (202)."""
    investigation_id: str
    status: str  # "planning"
    stream_url: str
<<<<<<< HEAD
=======
    attachments_count: int = 0

>>>>>>> 3f2aad0720f98c9ec9e0ece4edaeae6fd36f9058


class SubTaskResponse(BaseModel):
    agent: str
    goal: str


class InvestigationPlanResponse(BaseModel):
    """GET /investigations/{id}/plan response."""
    investigation_id: str
    sub_tasks: List[SubTaskResponse]
