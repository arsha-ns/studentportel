from fastapi import APIRouter, Depends, WebSocket, WebSocketDisconnect, HTTPException, status, Body
from sqlalchemy.orm import Session
from typing import List, Optional, Dict, Any
from uuid import uuid4
from datetime import datetime

from ..deps import get_db, get_current_student
from .. import crud
from ..auth import decode_token
from ..models import Student, ChatSession, ChatMessage, SearchHistory
from ..schemas import ChatSessionCreate, ChatSession as ChatSessionSchema
from ..schemas import ChatMessageCreate, ChatMessage as ChatMessageSchema
from ..schemas import AIRequest, AIResponse
from ..ai_utils import get_ai_response, create_ai_chain
from ..database import SessionLocal

router = APIRouter(tags=["chat"])

# REST endpoints for chat sessions
@router.post("/chat/sessions/", response_model=ChatSessionSchema)
async def create_chat_session(
    session_data: ChatSessionCreate = Body(...),
    db: Session = Depends(get_db),
    current_student: Student = Depends(get_current_student)
):
    """Create a new chat session"""
    chat_session = ChatSession(
        student_id=current_student.id,
        title=session_data.title or f"Chat {datetime.now().strftime('%Y-%m-%d %H:%M')}"
    )
    db.add(chat_session)
    db.commit()
    db.refresh(chat_session)
    return chat_session

@router.get("/chat/sessions/", response_model=List[ChatSessionSchema])
async def get_chat_sessions(
    db: Session = Depends(get_db),
    current_student: Student = Depends(get_current_student),
    skip: int = 0,
    limit: int = 100
):
    """Get all chat sessions for the current student"""
    sessions = db.query(ChatSession).filter(
        ChatSession.student_id == current_student.id
    ).order_by(ChatSession.updated_at.desc()).offset(skip).limit(limit).all()
    return sessions

@router.get("/chat/sessions/{session_id}", response_model=ChatSessionSchema)
async def get_chat_session(
    session_id: int,
    db: Session = Depends(get_db),
    current_student: Student = Depends(get_current_student)
):
    """Get a specific chat session"""
    session = db.query(ChatSession).filter(
        ChatSession.id == session_id,
        ChatSession.student_id == current_student.id
    ).first()
    if not session:
        raise HTTPException(status_code=404, detail="Chat session not found")
    return session

@router.get("/chat/sessions/{session_id}/messages", response_model=List[ChatMessageSchema])
async def get_chat_messages(
    session_id: int,
    db: Session = Depends(get_db),
    current_student: Student = Depends(get_current_student),
    skip: int = 0,
    limit: int = 100
):
    """Get all messages for a specific chat session"""
    # Verify session belongs to student
    session = db.query(ChatSession).filter(
        ChatSession.id == session_id,
        ChatSession.student_id == current_student.id
    ).first()
    if not session:
        raise HTTPException(status_code=404, detail="Chat session not found")
    
    messages = db.query(ChatMessage).filter(
        ChatMessage.session_id == session_id
    ).order_by(ChatMessage.created_at).offset(skip).limit(limit).all()
    return messages

@router.post("/chat/ai/query", response_model=AIResponse)
async def query_ai(
    request: AIRequest,
    db: Session = Depends(get_db),
    current_student: Student = Depends(get_current_student)
):
    """Query the AI without creating a chat session"""
    # Create AI chain
    chain = await create_ai_chain()
    
    # Get response
    response = await get_ai_response(
        chain=chain,
        query=request.query,
        student_id=current_student.id
    )
    
    return AIResponse(
        text=response["text"],
        source_metadata={"sources": response["source_documents"]}
    )

# WebSocket endpoint for chat
@router.websocket("/chat/ws/{session_id}")
async def websocket_chat(websocket: WebSocket, session_id: int):
    await websocket.accept()
    db = SessionLocal()
    try:
        # First message expected to include token
        data = await websocket.receive_json()
        token = data.get("token")
        if not token:
            await websocket.close(code=1008)
            return
        
        try:
            # Authenticate student
            payload = decode_token(token)
            student_id = int(payload.get("sub"))
            
            # Verify student exists
            student = db.query(Student).filter(Student.id == student_id).first()
            if not student:
                await websocket.close(code=1008)
                return
                
            # Verify chat session exists and belongs to student
            session = db.query(ChatSession).filter(
                ChatSession.id == session_id,
                ChatSession.student_id == student_id
            ).first()
            if not session:
                await websocket.send_json({"type": "error", "message": "Chat session not found"})
                await websocket.close(code=1008)
                return
                
        except Exception as e:
            print(f"Authentication error: {e}")
            await websocket.close(code=1008)
            return
            
        # Create AI chain
        chain = await create_ai_chain()
        
        # Send authentication success
        await websocket.send_json({"type": "info", "message": "auth_ok", "student_id": student_id})
        
        # Handle messages
        while True:
            msg = await websocket.receive_json()
            query = msg.get('message', '')
            
            if not query:
                await websocket.send_json({"type": "error", "message": "Empty message"})
                continue
                
            # Send typing indicator
            await websocket.send_json({"type": "status", "status": "typing"})
            
            # Get AI response
            response = await get_ai_response(
                chain=chain,
                query=query,
                student_id=student_id,
                session_id=session_id
            )
            
            # Send response
            await websocket.send_json({
                "type": "message", 
                "from": "ai", 
                "message": response["text"],
                "metadata": {"sources": response["source_documents"]}
            })
            
    except WebSocketDisconnect:
        print(f"WebSocket disconnected for session {session_id}")
        return
    except Exception as e:
        print(f"Error in websocket: {e}")
        await websocket.send_json({"type": "error", "message": str(e)})
    finally:
        db.close()