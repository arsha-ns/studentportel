from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List, Dict, Any, Union
from datetime import datetime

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
    full_name: Optional[str] = None
    is_active: bool = True
    access_token: Optional[str] = None

    class Config:
        from_attributes = True

class AcademicRecordBase(BaseModel):
    course_name: str
    course_code: str
    grade: Optional[str] = None
    semester: str
    year: int
    credits: float
    
class AcademicRecordCreate(AcademicRecordBase):
    student_id: int
    
class AcademicRecord(AcademicRecordBase):
    id: int
    student_id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

class ChatMessageBase(BaseModel):
    content: str
    is_from_student: bool = True
    
class ChatMessageCreate(ChatMessageBase):
    session_id: int
    source_metadata: Optional[Dict[str, Any]] = None
    
class ChatMessage(ChatMessageBase):
    id: int
    session_id: int
    created_at: datetime
    source_metadata: Optional[Dict[str, Any]] = None
    
    class Config:
        from_attributes = True

class ChatSessionBase(BaseModel):
    title: Optional[str] = "New Chat"
    
class ChatSessionCreate(ChatSessionBase):
    student_id: int
    
class ChatSession(ChatSessionBase):
    id: int
    student_id: int
    session_id: str
    created_at: datetime
    updated_at: datetime
    messages: List[ChatMessage] = []
    
    class Config:
        from_attributes = True

class SearchHistoryBase(BaseModel):
    query: str
    
class SearchHistoryCreate(SearchHistoryBase):
    student_id: int
    
class SearchHistory(SearchHistoryBase):
    id: int
    student_id: int
    created_at: datetime
    
    class Config:
        from_attributes = True

class DocumentChunkBase(BaseModel):
    content: str
    source: str
    source_metadata: Optional[Dict[str, Any]] = None
    
class DocumentChunkCreate(DocumentChunkBase):
    pass
    
class DocumentChunk(DocumentChunkBase):
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True

class AIRequest(BaseModel):
    query: str
    student_id: int
    session_id: Optional[int] = None
    
class AIResponse(BaseModel):
    answer: str
    sources: Optional[List[Dict[str, Any]]] = None
    source_metadata: Optional[Dict[str, Any]] = None
