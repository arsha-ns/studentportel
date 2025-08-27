import os
import sys
import asyncio
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add the current directory to the path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Import database modules
from app.database import engine, Base, init_pgvector
from app.models import Student, ChatSession, ChatMessage, AcademicRecord
from app import database

async def init_db():
    print("Initializing database...")
    
    # Create tables
    Base.metadata.create_all(bind=engine)
    
    # Initialize pgvector extension if using PostgreSQL
    if "postgresql" in database.DATABASE_URL:
        init_pgvector()
    
    print("Database initialized successfully!")

if __name__ == "__main__":
    asyncio.run(init_db())