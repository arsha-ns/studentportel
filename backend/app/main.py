from fastapi import FastAPI, Depends, HTTPException, Request, WebSocket, WebSocketDisconnect
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from . import database, models, schemas, auth
from .routes import auth_routes, chat_routes
from typing import List, Dict, Any
import json
import os
import asyncio

from fastapi.middleware.cors import CORSMiddleware

# Import config settings
from .config import settings


from fastapi import FastAPI, Depends, HTTPException, Request, WebSocket, WebSocketDisconnect
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from . import database, models, schemas, auth
from .routes import auth_routes, chat_routes
from .ai_utils import create_ai_chain, create_vector_store, update_student_embedding, create_student_document
from typing import List, Dict, Any
import json
import os
import asyncio
from langchain.memory import ConversationBufferMemory
from langchain.chains import ConversationalRetrievalChain

from fastapi.middleware.cors import CORSMiddleware

# Import config settings
from .config import settings

# Initialize AI components
try:
    from langchain_community.embeddings import HuggingFaceEmbeddings
    from langchain_community.vectorstores import Chroma
    from langchain_ollama import OllamaLLM
    from langchain.chains import ConversationalRetrievalChain
    from langchain.memory import ConversationBufferMemory
    from langchain.text_splitter import RecursiveCharacterTextSplitter
    
    # Initialize embedding model
    embedding_model = HuggingFaceEmbeddings(model_name=settings.EMBEDDING_MODEL)
    
    # Initialize LLM
    llm = OllamaLLM(model=settings.MODEL_NAME, base_url=settings.OLLAMA_BASE_URL)
    
    AI_ENABLED = True
except ImportError as e:
    print(f"AI components not available: {e}")
    AI_ENABLED = False

app = FastAPI(title="Student Portal API with AI Assistant")


app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:5174", "http://localhost:5175", "http://127.0.0.1:5173", "http://127.0.0.1:5174", "http://127.0.0.1:5175"],  # Frontend origins
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth_routes.router)
app.include_router(chat_routes.router)

# Create tables
models.Base.metadata.create_all(bind=database.engine)

# Create test users if they don't exist
def create_test_users(db: Session = Depends(database.get_db)):
    test_users = [
        {"email": "test@example.com", "password": "password"},
        {"email": "student1@example.com", "password": "student1"},
        {"email": "student2@example.com", "password": "student2"},
        {"email": "admin@example.com", "password": "admin123"}
    ]
    
    for user_data in test_users:
        test_user = db.query(models.Student).filter(models.Student.email == user_data["email"]).first()
        if not test_user:
            test_user = models.Student(email=user_data["email"], password=user_data["password"], is_active=True)
            db.add(test_user)
            db.commit()
            db.refresh(test_user)
    
    return "Test users created"

# WebSocket connection manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}

    async def connect(self, websocket: WebSocket, client_id: str):
        await websocket.accept()
        self.active_connections[client_id] = websocket

    def disconnect(self, client_id: str):
        if client_id in self.active_connections:
            del self.active_connections[client_id]

    async def send_message(self, message: str, client_id: str):
        if client_id in self.active_connections:
            await self.active_connections[client_id].send_text(message)

manager = ConnectionManager()

# Vector store for semantic search
vector_store = None

@app.on_event("startup")
async def startup_event():
    db = next(database.get_db())
    create_test_users(db=db)
    
    # Initialize pgvector extension
    if "postgresql" in database.DATABASE_URL:
        database.init_pgvector()
    
    # Initialize vector store if AI is enabled
    if AI_ENABLED:
        try:
            # Update embeddings for all students
            students = db.query(models.Student).all()
            for student in students:
                await update_student_embedding(student.id)
                
            # Create vector store from student data
            documents = []
            for student in students:
                student_docs = await create_student_document(student.id)
                if student_docs:
                    documents.extend(student_docs)
                    
            if documents:
                # Create vector store
                global vector_store
                vector_store = await create_vector_store(documents)
                print("Vector store initialized successfully")
            else:
                print("No documents available for vector store")
        except Exception as e:
            print(f"Error initializing vector store: {e}")

# Root endpoints
@app.get("/")
def root():
    return {"status": "ok", "ai_enabled": AI_ENABLED}

@app.get("/health")
def health():
    return {"status": "ok", "db": "ok"}

@app.post("/login", response_model=schemas.StudentOut)
def login(student: schemas.StudentLogin, db: Session = Depends(database.get_db)):
    db_student = auth.get_student_by_email(db, student.email)
    if not db_student or student.password != db_student.password:
        raise HTTPException(status_code=400, detail="Invalid email or password")
    
    # Generate access token
    access_token = auth.create_access_token(subject=str(db_student.id))
    
    # Create a copy of the student object and add the access token
    student_out = schemas.StudentOut(
        id=db_student.id,
        email=db_student.email,
        is_active=db_student.is_active,
        access_token=access_token
    )
    
    return student_out

@app.options("/login")
def login_options():
    return {}

@app.get("/students", response_model=list[schemas.StudentOut])
def get_students(db: Session = Depends(database.get_db)):
    students = db.query(models.Student).all()
    return students

@app.get("/students/login-details")
def get_student_login_details(db: Session = Depends(database.get_db)):
    students = db.query(models.Student).all()
    login_details = [{
        "email": student.email,
        "password": student.password
    } for student in students]
    return login_details

# AI Chatbot WebSocket endpoint
@app.websocket("/ws/chat/{client_id}")
async def websocket_endpoint(websocket: WebSocket, client_id: str, db: Session = Depends(database.get_db)):
    print(f"WebSocket connection attempt from client: {client_id}")
    await manager.connect(websocket, client_id)
    
    # Initialize conversation memory
    memory = ConversationBufferMemory(
        memory_key="chat_history",
        return_messages=True
    )
    
    # Initialize conversation chain if AI is enabled and vector store exists
    if AI_ENABLED and vector_store:
        qa_chain = ConversationalRetrievalChain.from_llm(
            llm=llm,
            retriever=vector_store.as_retriever(search_kwargs={"k": 3}),
            memory=memory,
            verbose=True
        )
    
    try:
        while True:
            # Receive message from client
            data = await websocket.receive_text()
            message_data = json.loads(data)
            user_message = message_data.get("message", "")
            student_id = message_data.get("student_id")
            
            print(f"Received message from client {client_id} with student_id: {student_id}")
            
            # Save message to database if student_id is provided
            if student_id:
                chat_message = models.ChatMessage(
                    content=user_message,
                    is_from_user=True,
                    student_id=student_id
                )
                db.add(chat_message)
                db.commit()
            else:
                print(f"Warning: No student_id provided for message: {user_message}")
                # Continue processing without saving to database
            
            # Process message with AI if enabled
            if AI_ENABLED and vector_store:
                try:
                    # Get response from AI
                    response = await asyncio.to_thread(
                        qa_chain,
                        {"question": user_message}
                    )
                    ai_response = response["answer"]
                except Exception as e:
                    ai_response = f"Sorry, I encountered an error: {str(e)}"
            else:
                # Fallback response if AI is not enabled
                ai_response = "AI is not currently enabled. Please contact support."
            
            # Save AI response to database if student_id is provided
            if student_id:
                ai_message = models.ChatMessage(
                    content=ai_response,
                    is_from_user=False,
                    student_id=student_id
                )
                db.add(ai_message)
                db.commit()
            else:
                print(f"Warning: No student_id provided for AI response")
            
            # Send response back to client
            await manager.send_message(json.dumps({"message": ai_response}), client_id)
    except WebSocketDisconnect:
        manager.disconnect(client_id)
    except Exception as e:
        print(f"Error in WebSocket: {e}")
        manager.disconnect(client_id)
