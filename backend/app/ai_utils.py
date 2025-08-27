# backend/app/ai_utils.py
from typing import List, Dict, Any, Optional, Union
import json
import os
import uuid
import numpy as np

from langchain.chains import ConversationalRetrievalChain
from langchain.memory import ConversationBufferMemory
from langchain_community.vectorstores import Chroma
from langchain_community.llms import Ollama
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.schema import Document

from .config import settings
from .models import Student, AcademicRecord, ChatSession, ChatMessage, SearchHistory, DocumentChunk
from .database import SessionLocal, USE_POSTGRES


async def create_student_document(student_id: int) -> List[Document]:
    """Create documents with student information for the AI to use"""
    db = SessionLocal()
    try:
        student = db.query(Student).filter(Student.id == student_id).first()
        if not student:
            return []
        
        documents = []
        
        # Create a document with student information
        student_info = f"Student ID: {student.id}\nEmail: {student.email}\n"
        if student.full_name:
            student_info += f"Name: {student.full_name}\n"
        
        documents.append(Document(
            page_content=student_info,
            metadata={
                "source": "student_profile",
                "student_id": student.id
            }
        ))
        
        # Add academic records as separate documents
        records = db.query(AcademicRecord).filter(AcademicRecord.student_id == student_id).all()
        for record in records:
            record_doc = f"Course: {record.course_name} ({record.course_code})\n"
            record_doc += f"Grade: {record.grade}\n"
            record_doc += f"Semester: {record.semester} {record.year}\n"
            record_doc += f"Credits: {record.credits}\n"
            
            documents.append(Document(
                page_content=record_doc,
                metadata={
                    "source": "academic_record",
                    "student_id": student.id,
                    "record_id": record.id,
                    "course_code": record.course_code,
                    "semester": record.semester,
                    "year": record.year
                }
            ))
        
        return documents
    finally:
        db.close()


async def create_vector_store(documents: List[Document], persist_directory: Optional[str] = None) -> Optional[Chroma]:
    """Create a vector store from documents"""
    try:
        # Initialize embedding model
        embedding_model = HuggingFaceEmbeddings(model_name=settings.EMBEDDING_MODEL)
        
        # Create vector store
        if persist_directory:
            vector_store = Chroma.from_documents(
                documents=documents,
                embedding=embedding_model,
                persist_directory=persist_directory
            )
        else:
            vector_store = Chroma.from_documents(
                documents=documents,
                embedding=embedding_model
            )
        
        return vector_store
    except Exception as e:
        print(f"Error creating vector store: {e}")
        return None


async def create_ai_chain(vector_store: Chroma, session_id: str = None) -> Optional[ConversationalRetrievalChain]:
    """Create a conversational retrieval chain for the AI assistant"""
    try:
        # Initialize LLM
        llm = Ollama(
            model=settings.MODEL_NAME, 
            base_url=settings.OLLAMA_BASE_URL,
            temperature=0.7
        )
        
        # Create memory
        memory = ConversationBufferMemory(
            memory_key="chat_history",
            return_messages=True
        )
        
        # Create chain
        chain = ConversationalRetrievalChain.from_llm(
            llm=llm,
            retriever=vector_store.as_retriever(search_kwargs={"k": 5}),
            memory=memory,
            verbose=True,
            return_source_documents=True
        )
        
        return chain
    except Exception as e:
        print(f"Error creating AI chain: {e}")
        return None


async def get_ai_response(chain: ConversationalRetrievalChain, query: str, student_id: int, session_id: Optional[int] = None) -> Dict[str, Any]:
    """Get a response from the AI chain and save to database"""
    db = SessionLocal()
    try:
        # Save search history
        search_history = SearchHistory(
            student_id=student_id,
            query=query
        )
        db.add(search_history)
        db.commit()
        db.refresh(search_history)
        
        # Get response from chain
        response = await chain.acall(query)
        
        # Extract answer and sources
        answer = response["answer"]
        sources = response.get("source_documents", [])
        
        # Format source metadata
        source_metadata = []
        for i, doc in enumerate(sources):
            source_metadata.append({
                "content": doc.page_content,
                "metadata": doc.metadata,
                "relevance_score": 1.0 - (i * 0.1)  # Simple relevance scoring
            })
        
        # Save message to database if session exists
        if session_id:
            # Save user message
            user_message = ChatMessage(
                session_id=session_id,
                content=query,
                is_from_student=True
            )
            db.add(user_message)
            
            # Save AI response
            ai_message = ChatMessage(
                session_id=session_id,
                content=answer,
                is_from_student=False,
                source_metadata={"sources": source_metadata}
            )
            db.add(ai_message)
            db.commit()
        
        # Format response
        return {
            "text": answer,
            "source_documents": source_metadata
        }
    except Exception as e:
        print(f"Error getting AI response: {e}")
        return {"text": f"I'm sorry, I encountered an error: {str(e)}", "source_documents": []}
    finally:
        db.close()


async def update_student_embedding(student_id: int) -> bool:
    """Update the embedding for a student"""
    db = SessionLocal()
    try:
        # Get student
        student = db.query(Student).filter(Student.id == student_id).first()
        if not student:
            return False
        
        # Initialize embedding model
        embedding_model = HuggingFaceEmbeddings(model_name=settings.EMBEDDING_MODEL)
        
        # Create documents
        documents = await create_student_document(student_id)
        if not documents:
            return False
            
        # Combine all documents into one for student embedding
        combined_text = "\n\n".join([doc.page_content for doc in documents])
        
        # Generate embedding
        embedding = embedding_model.embed_documents([combined_text])[0]
        
        # Update student
        if USE_POSTGRES:
            # For PostgreSQL with pgvector
            student.embedding = embedding
        else:
            # For SQLite, store as JSON string
            student.embedding = json.dumps(embedding)
            
        # Update academic records with embeddings
        records = db.query(AcademicRecord).filter(AcademicRecord.student_id == student_id).all()
        for record in records:
            record_text = f"Course: {record.course_name} ({record.course_code})\n"
            record_text += f"Grade: {record.grade}\n"
            record_text += f"Semester: {record.semester} {record.year}\n"
            record_text += f"Credits: {record.credits}\n"
            
            record_embedding = embedding_model.embed_documents([record_text])[0]
            
            if USE_POSTGRES:
                record.embedding = record_embedding
            else:
                record.embedding = json.dumps(record_embedding)
        
        db.commit()
        return True
    except Exception as e:
        print(f"Error updating student embedding: {e}")
        return False
    finally:
        db.close()


async def process_and_store_documents(documents: List[Document]) -> bool:
    """Process and store documents in the database"""
    db = SessionLocal()
    try:
        # Initialize embedding model
        embedding_model = HuggingFaceEmbeddings(model_name=settings.EMBEDDING_MODEL)
        
        # Text splitter for chunking
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200
        )
        
        # Split documents into chunks
        chunks = text_splitter.split_documents(documents)
        
        # Store chunks in database
        for chunk in chunks:
            # Generate embedding
            embedding = embedding_model.embed_documents([chunk.page_content])[0]
            
            # Create document chunk
            doc_chunk = DocumentChunk(
                content=chunk.page_content,
                source=chunk.metadata.get("source", "unknown"),
                source_metadata=chunk.metadata
            )
            
            # Set embedding based on database type
            if USE_POSTGRES:
                doc_chunk.embedding = embedding
            else:
                doc_chunk.embedding = json.dumps(embedding)
                
            db.add(doc_chunk)
            
        db.commit()
        return True
    except Exception as e:
        print(f"Error processing documents: {e}")
        return False
    finally:
        db.close()