import os
import sys
import asyncio
from dotenv import load_dotenv
from passlib.context import CryptContext

# Load environment variables
load_dotenv()

# Add the current directory to the path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Import database modules
from app.database import SessionLocal
from app.models import Student, ChatSession, ChatMessage, AcademicRecord
from app.ai_utils import update_student_embedding
from app.main import embedding_model

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

async def seed_db():
    print("Seeding database with sample data...")
    
    # Create database session
    db = SessionLocal()
    
    try:
        # Check if database already has data
        if db.query(Student).count() > 0:
            print("Database already has data. Skipping seeding.")
            return
        
        # Create sample students
        students = [
            Student(
                email="john.doe@example.com",
                password=pwd_context.hash("password123"),
                full_name="John Doe",
                is_active=True
            ),
            Student(
                email="jane.smith@example.com",
                password=pwd_context.hash("password123"),
                full_name="Jane Smith",
                is_active=True
            ),
            Student(
                email="bob.johnson@example.com",
                password=pwd_context.hash("password123"),
                full_name="Bob Johnson",
                is_active=True
            )
        ]
        
        # Add students to database
        db.add_all(students)
        db.commit()
        
        # Refresh students to get their IDs
        for student in students:
            db.refresh(student)
        
        # Create academic records
        academic_records = [
            # John Doe's records
            AcademicRecord(
                student_id=students[0].id,
                course="CS101",
                grade="A",
                semester="Fall 2023"
            ),
            AcademicRecord(
                student_id=students[0].id,
                course="MATH201",
                grade="B+",
                semester="Fall 2023"
            ),
            AcademicRecord(
                student_id=students[0].id,
                course="ENG102",
                grade="A-",
                semester="Spring 2023"
            ),
            
            # Jane Smith's records
            AcademicRecord(
                student_id=students[1].id,
                course="BIO101",
                grade="A",
                semester="Fall 2023"
            ),
            AcademicRecord(
                student_id=students[1].id,
                course="CHEM201",
                grade="A-",
                semester="Fall 2023"
            ),
            AcademicRecord(
                student_id=students[1].id,
                course="PHYS102",
                grade="B+",
                semester="Spring 2023"
            ),
            
            # Bob Johnson's records
            AcademicRecord(
                student_id=students[2].id,
                course="HIST101",
                grade="B",
                semester="Fall 2023"
            ),
            AcademicRecord(
                student_id=students[2].id,
                course="POL201",
                grade="A",
                semester="Fall 2023"
            ),
            AcademicRecord(
                student_id=students[2].id,
                course="SOC102",
                grade="B+",
                semester="Spring 2023"
            )
        ]
        
        # Add academic records to database
        db.add_all(academic_records)
        db.commit()
        
        # Create chat sessions
        chat_sessions = [
            ChatSession(
                student_id=students[0].id,
                title="Help with CS101"
            ),
            ChatSession(
                student_id=students[1].id,
                title="Questions about BIO101"
            ),
            ChatSession(
                student_id=students[2].id,
                title="History assignment help"
            )
        ]
        
        # Add chat sessions to database
        db.add_all(chat_sessions)
        db.commit()
        
        # Refresh chat sessions to get their IDs
        for session in chat_sessions:
            db.refresh(session)
        
        # Create chat messages
        chat_messages = [
            # John Doe's messages
            ChatMessage(
                content="Hi, I need help with my CS101 assignment.",
                is_from_student=True,
                session_id=chat_sessions[0].id
            ),
            ChatMessage(
                content="I'd be happy to help with your CS101 assignment. What specific part are you struggling with?",
                is_from_student=False,
                session_id=chat_sessions[0].id
            ),
            
            # Jane Smith's messages
            ChatMessage(
                content="Can you explain photosynthesis to me?",
                is_from_student=True,
                session_id=chat_sessions[1].id
            ),
            ChatMessage(
                content="Photosynthesis is the process by which plants convert light energy into chemical energy. It involves capturing light energy to convert carbon dioxide and water into glucose and oxygen.",
                is_from_student=False,
                session_id=chat_sessions[1].id
            ),
            
            # Bob Johnson's messages
            ChatMessage(
                content="I need help with my history essay on World War II.",
                is_from_student=True,
                session_id=chat_sessions[2].id
            ),
            ChatMessage(
                content="I can help with your World War II essay. What specific aspect of World War II are you focusing on?",
                is_from_student=False,
                session_id=chat_sessions[2].id
            )
        ]
        
        # Add chat messages to database
        db.add_all(chat_messages)
        db.commit()
        
        # Update embeddings for students
        for student in students:
            await update_student_embedding(student.id, embedding_model)
        
        print("Database seeded successfully!")
    
    except Exception as e:
        print(f"Error seeding database: {e}")
        db.rollback()
    
    finally:
        db.close()

if __name__ == "__main__":
    asyncio.run(seed_db())