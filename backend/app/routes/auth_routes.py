# from fastapi import APIRouter, Depends, HTTPException, status
# from sqlalchemy.orm import Session
# from .. import schemas, crud, auth
# from ..deps import get_db
# from fastapi.security import OAuth2PasswordRequestForm
#
# router = APIRouter(prefix="/auth", tags=["auth"])
#
# @router.post("/register", response_model=schemas.StudentOut)
# def register(student_in: schemas.StudentCreate, db: Session = Depends(get_db)):
#     existing = crud.get_student_by_email(db, student_in.email)
#     if existing:
#         raise HTTPException(status_code=400, detail="Email already registered")
#     student = crud.create_student(db, student_in.email, student_in.password, student_in.full_name)
#     return student
#
#
# @router.post("/token", response_model=schemas.Token)
# def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
#     student = crud.get_student_by_email(db, form_data.username)
#     if not student or not crud.verify_password(form_data.password, student.hashed_password):
#         raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect username or password")
#     access_token = auth.create_access_token(subject=str(student.id))
#     return {"access_token": access_token, "token_type": "bearer"}