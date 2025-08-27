# from sqlalchemy import create_engine
# from sqlalchemy.orm import sessionmaker, declarative_base
# from .config import DATABASE_URL
#
# engine = create_engine(DATABASE_URL, echo=False, future=True)
# SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
# Base = declarative_base()
#
# # helper dependency (used in deps.py)



from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Force SQLite for development
USE_POSTGRES = False

# Force SQLite for development
DATABASE_URL = "sqlite:///./student_portal.db"
connect_args = {}
print("Using SQLite database for development")

# Create engine
if USE_POSTGRES:
    engine = create_engine(
        DATABASE_URL,
        pool_pre_ping=True,
        connect_args=connect_args
    )
else:
    # SQLite doesn't support the check_same_thread parameter with pg8000
    engine = create_engine(
        DATABASE_URL,
        pool_pre_ping=True
    )

# Initialize pgvector extension if using PostgreSQL
def init_pgvector():
    if USE_POSTGRES:
        try:
            with engine.connect() as conn:
                conn.execute("CREATE EXTENSION IF NOT EXISTS vector;")
                conn.commit()
            print("pgvector extension initialized successfully")
        except Exception as e:
            print(f"Warning: Could not initialize pgvector extension: {e}")
    else:
        print("Skipping pgvector initialization for SQLite database")

# Create session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
