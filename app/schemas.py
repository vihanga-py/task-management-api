from datetime import date, datetime
from typing import Literal
from pydantic import (
    BaseModel, EmailStr, ConfigDict, Field
)


class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class UserResponse(BaseModel):
    id: int
    email: EmailStr

    model_config = ConfigDict(from_attributes=True)


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: str | None = None

    priority: Literal["low", "medium", "high"] = "medium"

    status: Literal[
        "pending", "in_progress", "completed"
    ] = "pending"

    due_date: date | None = None


class TaskUpdate(BaseModel):
    title: str | None = Field(
        default=None, min_length=1, max_length=200
    )
    description: str | None = None
    priority: Literal["low", "medium", "high"] | None = None

    status: Literal[
        "pending", "in_progress", "completed"
    ] | None = None

    due_date: date | None = None


class TaskResponse(TaskCreate):
    id: int
    user_id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)