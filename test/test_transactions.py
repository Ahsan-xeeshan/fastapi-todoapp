from test.test_main import client
from main import app
from fastapi import status
from router.auth import get_current_user
from database import SessionLocal
from models import Transaction


def override_get_current_user():
    return {"id": 1, "username": "testuser"}


def test_transaction():
    db = SessionLocal()

    db.query(Transaction).filter(Transaction.id ==99).delete()
    

    transaction = Transaction(
             id=99,
             title="Test Transaction",  
             amount=100.0,
             transaction_type="income",
             category="test",
             transaction_date="2023-01-01",
             owner_id=1
             )
    
    db.add(transaction)
    db.commit()

app.dependency_overrides[get_current_user] = override_get_current_user  


def test_read_transactions():
    response = client.get("/transactions")
    assert response.status_code == status.HTTP_200_OK

def test_read_specific_transaction():
    response = client.get("/transactions/99")
    assert response.status_code == status.HTTP_200_OK
    

def test_create_transaction():
    db = SessionLocal()
    db.query(Transaction).filter(Transaction.id == 0).delete()
    db.commit()
   
    request_data = {
        "id": 0, 
        "title": "New Transaction",
        "amount": 100.0,
        "transaction_type": "income",
        "category": "test",
        "transaction_date": "2023-01-01",
    }
    response = client.post("/transactions/", json=request_data)
    assert response.status_code == status.HTTP_201_CREATED
    assert response.json() == {"message": "Transaction created successfully"}


def test_update_transaction():
    request_data = {
        "title": "Updated Transaction",
        "amount": 150.0,
        "transaction_type": "expense",
        "category": "test",
        "transaction_date": "2023-01-02",
    }
    response = client.put("/transactions/99", json=request_data)
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == {"message": "Transaction updated successfully"}

def test_delete_transaction():
    response = client.delete("/transactions/99")
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == {"message": "Transaction deleted successfully"}