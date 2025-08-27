# from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey
# from sqlalchemy.orm import relationship
# from .database import Base
# import datetime
#
# class Student(Base):
#     __tablename__ = "students"
#     id = Column(Integer, primary_key=True, index=True)
#     email = Column(String, unique=True, index=True, nullable=False)
#     hashed_password = Column(String, nullable=False)
#     full_name = Column(String, nullable=True)
#     created_at = Column(DateTime, default=datetime.datetime.utcnow)
#
# class ChatMessage(Base):
#     __tablename__ = "chat_messages"
#     id = Column(Integer, primary_key=True, index=True)
#     session_id = Column(String, index=True)
#     sender = Column(String)  # student id or 'ai'
#     message = Column(Text)
#     created_at = Column(DateTime, default=datetime.datetime.utcnow)


from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, ForeignKey, Float, JSON
from sqlalchemy.orm import relationship
import datetime
import os
from .database import Base, USE_POSTGRES

# Import PostgreSQL-specific types if using PostgreSQL
if USE_POSTGRES:
    try:
        from sqlalchemy.dialects.postgresql import ARRAY, JSONB
        from sqlalchemy.ext.mutable import MutableList, MutableDict
        from pgvector.sqlalchemy import Vector
        has_pgvector = True
    except ImportError:
        has_pgvector = False
else:
    has_pgvector = False

class Student(Base):
    __tablename__ = "students"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    password = Column(String, nullable=False)
    is_active = Column(Boolean, default=True)
    full_name = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    
    # Add embedding based on database type
    if has_pgvector:
        embedding = Column(Vector(384), nullable=True)
    else:
        embedding = Column(String, nullable=True)
    
    # Relationships
    chat_sessions = relationship("ChatSession", back_populates="student")
    academic_records = relationship("AcademicRecord", back_populates="student")
    search_history = relationship("SearchHistory", back_populates="student")
    document_chunks = relationship("DocumentChunk", back_populates="student", primaryjoin="Student.id == DocumentChunk.student_id")


# We'll add embeddings to each model individually

class ChatSession(Base):
    __tablename__ = "chat_sessions"
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String, index=True)
    student_id = Column(Integer, ForeignKey("students.id"))
    title = Column(String, default="New Chat")
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)
    
    # Relationships
    student = relationship("Student", back_populates="chat_sessions")
    messages = relationship("ChatMessage", back_populates="session", cascade="all, delete-orphan")

class ChatMessage(Base):
    __tablename__ = "chat_messages"
    id = Column(Integer, primary_key=True, index=True)
    content = Column(Text)
    is_from_student = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    session_id = Column(Integer, ForeignKey("chat_sessions.id"))
    
    # Add embedding based on database type
    if has_pgvector:
        embedding = Column(Vector(384), nullable=True)
    else:
        embedding = Column(String, nullable=True)
    
    # Store metadata like sources, confidence, etc.
    if USE_POSTGRES:
        source_metadata = Column(JSONB, nullable=True)
    else:
        source_metadata = Column(JSON, nullable=True)
    
    # Relationships
    session = relationship("ChatSession", back_populates="messages")

class AcademicRecord(Base):
    __tablename__ = "academic_records"
    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"))
    course_name = Column(String)
    course_code = Column(String)
    grade = Column(String, nullable=True)
    semester = Column(String)
    year = Column(Integer)
    credits = Column(Float)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)
    
    # Add embedding based on database type for semantic search
    if has_pgvector:
        embedding = Column(Vector(384), nullable=True)
    else:
        embedding = Column(String, nullable=True)
    
    # Relationships
    student = relationship("Student", back_populates="academic_records", primaryjoin="Student.id == AcademicRecord.student_id")


class SearchHistory(Base):
    __tablename__ = "search_history"
    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"))
    query = Column(Text)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    
    # Add embedding based on database type
    if has_pgvector:
        embedding = Column(Vector(384), nullable=True)
    else:
        embedding = Column(String, nullable=True)
    
    # Relationships
    student = relationship("Student", back_populates="search_history")


class DocumentChunk(Base):
    __tablename__ = "document_chunks"
    id = Column(Integer, primary_key=True, index=True)
    content = Column(Text)
    source = Column(String)
    source_metadata = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    student_id = Column(Integer, ForeignKey("students.id"))
    
    # Add embedding based on database type
    if has_pgvector:
        embedding = Column(Vector(384), nullable=True)
    else:
        embedding = Column(String, nullable=True)
    
    # Relationships
    student = relationship("Student", back_populates="document_chunks", primaryjoin="Student.id == DocumentChunk.student_id")
