from pydantic import BaseModel


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class LoginForm(BaseModel):
    """Login via JSON body (email or username + password)."""
    login: str      # accepts email OR username
    password: str
