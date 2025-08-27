from sqlalchemy.orm import Session
from . import models
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def get_student_by_email(db: Session, email: str):
    return db.query(models.Student).filter(models.Student.email == email).first()

def get_student(db: Session, student_id: int):
    return db.query(models.Student).filter(models.Student.id == student_id).first()

def create_student(db: Session, email: str, password: str, full_name: str = None):
    hashed = pwd_context.hash(password)
    student = models.Student(email=email, hashed_password=hashed, full_name=full_name)
    db.add(student)
    db.commit()
    db.refresh(student)
    return student

def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)