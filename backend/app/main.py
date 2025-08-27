# from fastapi import FastAPI
# from .database import engine, Base
# from .routes import auth_routes, chat_routes
#
# # create tables (for demo). In prod use alembic migrations
# Base.metadata.create_all(bind=engine)
#
# app = FastAPI(title="Student Portal API")
# app.include_router(auth_routes.router)
# app.include_router(chat_routes.router)
#
# @app.get("/")
# def root():
#     return {"status": "ok"}
#
# @app.get("/health")
# def health():
#     return {"db": "ok"}


from fastapi import FastAPI, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from . import database, models, schemas, auth

from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()


app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:5174", "http://localhost:5175", "http://127.0.0.1:5173", "http://127.0.0.1:5174", "http://127.0.0.1:5175"],  # Frontend origins
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)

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

@app.on_event("startup")
async def startup_event():
    db = next(database.get_db())
    create_test_users(db=db)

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
