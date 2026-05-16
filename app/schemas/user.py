from typing import Literal, Optional

from pydantic import BaseModel, EmailStr


class UserRegister(BaseModel):
    email: EmailStr
    username: str
    full_name: str
    password: str
    role: Literal["student", "teacher"] = "student"


class UserUpdate(BaseModel):
    full_name: Optional[str] = None
    email: Optional[EmailStr] = None


class UserOut(BaseModel):
    id: int
    email: str
    username: str
    full_name: str
    role: str
    is_active: bool

    model_config = {"from_attributes": True}


class UserMe(BaseModel):
    """Minimal profile returned to the user themselves."""
    id: int
    email: str
    full_name: str
    role: str

    model_config = {"from_attributes": True}
