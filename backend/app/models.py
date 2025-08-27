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


from sqlalchemy import Column, Integer, String, Boolean
from .database import Base

class Student(Base):
    __tablename__ = "students"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True)
    password = Column(String)
    is_active = Column(Boolean, default=True)
