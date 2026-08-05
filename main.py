from fastapi import FastAPI, Depends,HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field
import models
from database import engine
from database import SessionLocal
from typing import Annotated, Optional
from fastapi.responses import JSONResponse
from router import auth,admin
from router.auth import get_current_user

app = FastAPI()

class Todo(BaseModel):
    id: int
    title: str
    description: str = Field(max_length=100)
    priority: int = Field(gt=0, lt=6)
    completed: bool


class TodoUpdate(BaseModel):
    title: Optional[str] = Field(default=None)
    description: Optional[str] =Field(default=None, max_length=100)
    priority: Optional[int] = Field(default=None, gt=0, lt=6)
    completed: Optional[bool] = Field(default=None)

models.Base.metadata.create_all(bind=engine)
app.include_router(auth.router )
app.include_router(admin.router)



def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

db_dependency = Annotated[Session, Depends(get_db)]
user_dependency = Annotated[dict, Depends(get_current_user)]

@app.get("/")
def read_todos(user: user_dependency, db: db_dependency):
    if user is None:
        raise HTTPException(status_code=401, detail="Unauthorized")
    todos = db.query(models.Todos).filter(models.Todos.owner_id == user.get("id")).all()
    return todos


@app.get("/todo/{todo_id}")
def read_todo(user: user_dependency, db: db_dependency, todo_id: int):
    if user is None:
        raise HTTPException(status_code=401, detail="Unauthorized")
    todo = db.query(models.Todos).filter(models.Todos.owner_id == user.get("id")).filter(models.Todos.id == todo_id).first()
    if todo is None:
        raise HTTPException(status_code=404, detail="Todo not found")
    return todo

@app.post("/create/")
def create_todos(user: user_dependency, db: db_dependency, new_todo: Todo):
    if user is None:
        raise HTTPException(status_code=401, detail="Unauthorized")
    todo_model = models.Todos(**new_todo.model_dump(), owner_id=user.get("id"))
    db.add(todo_model)
    db.commit()

    return JSONResponse(content={"message": "Todo created successfully"}, status_code=201)


@app.put("/edit/{todo_id}")
def update_todo(user: user_dependency, db: db_dependency, todo_id: int, update_todo: TodoUpdate):
    if user is None:
        raise HTTPException(status_code=401, detail="Unauthorized")
    todo = db.query(models.Todos).filter(models.Todos.owner_id == user.get("id")).filter(models.Todos.id == todo_id).first()
    if todo is None:
        raise HTTPException(status_code=404, detail="Todo not found")
    update_data = update_todo.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(todo, key, value)
    db.commit()
    return JSONResponse(content={"message": "Todo updated successfully"}, status_code=200)


@app.delete("/delete/{todo_id}")
def delete_todo(user: user_dependency, db: db_dependency, todo_id: int):
    if user is None:
        raise HTTPException(status_code=401, detail="Unauthorized")
    todo = db.query(models.Todos).filter(models.Todos.owner_id == user.get("id")).filter(models.Todos.id == todo_id).first()
    if todo is None:
        raise HTTPException(status_code=404, detail="Todo not found")
    db.delete(todo)
    db.commit()
    return JSONResponse(content={"message": "Todo deleted successfully"}, status_code=200)



# <===========admin power========>



@app.get("/user")
def get_user(user: user_dependency, db: db_dependency):
    if user is None:
        raise HTTPException(status_code=401, detail="Unauthorized")
    user_info = db.query(models.Users).filter(models.Users.id == user.get("id")).first()
    return user_info

