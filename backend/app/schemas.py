from pydantic import BaseModel, EmailStr
from typing import Optional

class StudentCreate(BaseModel):
    email: EmailStr
    password: str
    full_name: Optional[str] = None

class StudentLogin(BaseModel):
    email: str
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    sub: Optional[str] = None

class StudentOut(BaseModel):
    id: int
    email: str
    is_active: bool = True
    access_token: Optional[str] = None

    class Config:
        orm_mode = True
