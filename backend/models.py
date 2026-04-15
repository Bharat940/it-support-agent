from sqlmodel import SQLModel, Field
from datetime import datetime
from typing import Optional

# Simple user model for database
class User(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    email: str = Field(unique=True, index=True)
    role: str           # "admin" | "user" | "viewer"
    status: str         # "active" | "inactive"
    password: str
    license: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
