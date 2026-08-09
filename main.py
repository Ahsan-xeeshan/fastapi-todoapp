from datetime import date
from fastapi import FastAPI, Depends,HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field
import models
from models import Transaction
from database import engine
from database import SessionLocal
from typing import Annotated, Optional, Literal
from fastapi.responses import JSONResponse
from router import auth
from router.auth import get_current_user
from fastapi.encoders import jsonable_encoder

app = FastAPI()

class CreateTransaction(BaseModel):
    title: str
    amount: float = Field(gt=0)
    transaction_type: Literal["income", "expense"] = Field(
        description="Must be either income or expense",
        examples=["income", "expense"],
    )
    category: str
    transaction_date: date 


class TransactionUpdate(BaseModel):
    title: Optional[str] = Field(default=None)
    amount: Optional[float] = Field(default=None, gt=0)
    transaction_type: Optional[Literal["income", "expense"]] = Field(default=None,description="Must be either income or expense",
            examples=["income", "expense"],)
    category: Optional[str] = Field(default=None)
    transaction_date: Optional[date] = Field(default=None)

models.Base.metadata.create_all(bind=engine)
app.include_router(auth.router )




def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

db_dependency = Annotated[Session, Depends(get_db)]
user_dependency = Annotated[dict, Depends(get_current_user)]

@app.get("/transactions")
def read_transactions(user: user_dependency, db: db_dependency):
    if user is None:
        raise HTTPException(status_code=401, detail="Unauthorized")
    transactions = db.query(Transaction).filter(Transaction.owner_id == user.get("id")).all()
    if not transactions:
        return JSONResponse(
            status_code=200,
            content={"message": "No transactions found", "transactions": []},
        )

    return JSONResponse(
        status_code=200,
        content=jsonable_encoder({
            "message": "Transactions retrieved successfully",
            "transactions": transactions,
        }),
    )


@app.get("/transactions/filter")
def filter_transactions(
    user: user_dependency,
    db: db_dependency,
    transaction_type: Optional[Literal["income", "expense"]] = None,
    category: Optional[str] = None,
    min_amount: Optional[float] = None,
    max_amount: Optional[float] = None,
):
    if user is None:
        raise HTTPException(status_code=401, detail="Unauthorized")

    query = db.query(Transaction).filter(
        Transaction.owner_id == user.get("id")
    )

    if transaction_type is not None:
        query = query.filter(
            Transaction.transaction_type == transaction_type
        )
    if category is not None:
        query = query.filter(Transaction.category == category)
    if max_amount is not None:
        query = query.filter(Transaction.amount <= max_amount)
    if min_amount is not None:
        query = query.filter(Transaction.amount >= min_amount)

    return query.all()



@app.get("/transactions/{transaction_id}")
def read_transaction(user: user_dependency, db: db_dependency, transaction_id: int):
    if user is None:
        raise HTTPException(status_code=401, detail="Unauthorized")
    transaction = db.query(Transaction).filter(Transaction.owner_id == user.get("id")).filter(Transaction.id == transaction_id).first()
    if transaction is None:
        raise HTTPException(status_code=404, detail="Transaction not found")
    return transaction



@app.post("/transactions/")
def create_transactions(user: user_dependency, db: db_dependency, new_transaction: CreateTransaction):
    if user is None:
        raise HTTPException(status_code=401, detail="Unauthorized")
    transaction_model = Transaction(**new_transaction.model_dump(), owner_id=user.get("id"))
    db.add(transaction_model)
    db.commit()

    return JSONResponse(
    status_code=201,
    content=jsonable_encoder({
        "message": "Transaction created successfully",
        "transaction": {
            "id": transaction_model.id,
            "title": transaction_model.title,
            "amount": transaction_model.amount,
            "transaction_type": transaction_model.transaction_type,
            "category": transaction_model.category,
            "transaction_date": transaction_model.transaction_date,
            "owner_id": transaction_model.owner_id,
        },
    }),
)


@app.put("/transactions/{transaction_id}")
def update_transaction(user: user_dependency, db: db_dependency, transaction_id: int, update_transaction: TransactionUpdate):
    if user is None:
        raise HTTPException(status_code=401, detail="Unauthorized")
    transaction = db.query(Transaction).filter(Transaction.owner_id == user.get("id")).filter(Transaction.id == transaction_id).first()
    if transaction is None:
        raise HTTPException(status_code=404, detail="Transaction not found")
    update_data = update_transaction.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(transaction, key, value)
    db.commit()
    return JSONResponse(content={"message": "Transaction updated successfully"}, status_code=200)


@app.delete("/transactions/{transaction_id}")
def delete_transaction(user: user_dependency, db: db_dependency, transaction_id: int):
    if user is None:
        raise HTTPException(status_code=401, detail="Unauthorized")
    transaction = db.query(Transaction).filter(Transaction.owner_id == user.get("id")).filter(Transaction.id == transaction_id).first()
    if transaction is None:
        raise HTTPException(status_code=404, detail="Transaction not found")
    db.delete(transaction)
    db.commit()
    return JSONResponse(content={"message": "Transaction deleted successfully"}, status_code=200)




