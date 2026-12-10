"""
KavachAI — Session Pydantic Schemas
Mirrors: API_Reference.md §2
"""

from pydantic import BaseModel
from typing import Optional


class SessionCreate(BaseModel):
    """POST /session request body (FR-ACC-1)."""
    name: str
    department: str


class SessionResponse(BaseModel):
    """POST /session response body."""
    session_id: str
    name: str
    department: str
    issued_at: str
<<<<<<< HEAD
=======
    expires_at: Optional[str] = None
    roles: list[str] = []


class SessionRevokeRequest(BaseModel):
    """POST /session/revoke request body."""
    session_id: Optional[str] = None


class SessionRevokeResponse(BaseModel):
    """POST /session/revoke response body."""
    session_id: str
    revoked: bool
    message: str
>>>>>>> 3f2aad0720f98c9ec9e0ece4edaeae6fd36f9058
