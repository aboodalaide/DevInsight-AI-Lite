"""Pydantic request and response schemas."""
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

Priority = Literal["Low", "Medium", "High", "Critical"]
Status = Literal["Open", "In Progress", "Resolved", "Closed"]
Role = Literal["Reporter", "Developer", "Administrator"]


class IssueCreate(BaseModel):
    title: str = Field(min_length=3, max_length=200)
    description: str = Field(min_length=1, max_length=10000)
    priority: Priority = "Medium"
    status: Status = "Open"
    assignee_id: int | None = Field(default=None, gt=0)
    category_id: int | None = Field(default=None, gt=0)


class IssueUpdate(BaseModel):
    title: str = Field(min_length=3, max_length=200)
    description: str = Field(min_length=1, max_length=10000)
    priority: Priority
    status: Status
    assignee_id: int | None = Field(default=None, gt=0)
    category_id: int | None = Field(default=None, gt=0)


class IssueRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    title: str
    description: str
    priority: Priority
    status: Status
    reporter_id: int | None
    assignee_id: int | None
    category_id: int | None
    created_at: datetime
    updated_at: datetime


class UserRegister(BaseModel):
    username: str = Field(min_length=3, max_length=50, pattern=r"^[A-Za-z0-9_.-]+$")
    password: str = Field(min_length=12, max_length=128)


class UserLogin(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    password: str = Field(min_length=1, max_length=128)


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    username: str
    role: Role


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int


class IssueTextInput(BaseModel):
    text: str = Field(min_length=3, max_length=10000)


class ClassificationSuggestion(BaseModel):
    category: str
    confidence: float
    advisory: bool = True


class DuplicateMatch(BaseModel):
    issue_id: int
    title: str
    status: str
    similarity: float


class DuplicateSuggestions(BaseModel):
    issue_id: int
    matches: list[DuplicateMatch]
    advisory: bool = True


class UserRoleUpdate(BaseModel):
    role: Role


class IssueStatusUpdate(BaseModel):
    status: Status
