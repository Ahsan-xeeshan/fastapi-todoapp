from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from database import SessionLocal
from datetime import timedelta ,datetime, timezone
from models import Users
from sqlalchemy.orm import Session
from fastapi.responses import JSONResponse
from passlib.context import CryptContext
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer
from jose import jwt, JWTError
from  router.auth import get_current_user
import models

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

db_dependency = Annotated[Session, Depends(get_db)]
user_dependency = Annotated[dict, Depends(get_current_user)]


@router.get("/admin/todos")
def read_todos(user: user_dependency, db: db_dependency):
    if user is None or user.get('role')!= 'admin':
        raise HTTPException(status_code=401, detail="Unauthorized")
    todos = db.query(models.Todos).all()
    return todos

@router.get("/admin/todo/{todo_id}")
def read_todo(user: user_dependency, db: db_dependency, todo_id: int):
    if user is None or user.get('role')!= 'admin':
        raise HTTPException(status_code=401, detail="Unauthorized")
    todo = db.query(models.Todos).filter(models.Todos.id == todo_id).first()
    if todo is None:
        raise HTTPException(status_code=404, detail="Todo not found")
    return todo

@router.delete("/admin/todo/{todo_id}")
def delete_todo_by_admin(user: user_dependency, db: db_dependency, todo_id: int):    
    if user is None or user.get('role')!= 'admin':
        raise HTTPException(status_code=401, detail="Unauthorized") 
    todo = db.query(models.Todos).filter(models.Todos.id == todo_id).first()
    if todo is None:
        raise HTTPException(status_code=404, detail="Todo not found")
    db.delete(todo)
    db.commit()
    return JSONResponse(content={"message": "Todo deleted successfully"}, status_code=200)
