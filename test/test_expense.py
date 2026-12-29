from main import app
from test.test_main import client
from fastapi import status
from router.auth import get_current_user
from database import SessionLocal
from models import TRANSACTIONS,USER
from datetime import date

db = SessionLocal()

user = db.query(USER).filter(USER.username == "testuser").first()

if user is None:
    user = USER(
        username="testuser",
        email="test@gmail.com",
        hashed_password="123456"
    )
    db.add(user)
    db.commit()
    db.refresh(user)

user_id = user.id
db.close()


def override_get_current_user():
    return {
        "id": user_id,
        "username": "testuser"
    }

app.dependency_overrides[get_current_user] = override_get_current_user
app.dependency_overrides[get_current_user] = override_get_current_user

def test_transaction():
    db = SessionLocal()
    db.query(TRANSACTIONS).filter(TRANSACTIONS.id == 99).delete()
    db.commit()

    tx = TRANSACTIONS(
        id=99,
        title="Testing",
        amount=500,
        type="expense",
        category="Food",
        date=date(2026, 12, 28),
        owner_id=user_id
    )
    db.add(tx)
    db.commit()
    


def test_create_transaction():
    request_data = {
        "title": "Testing",
        "amount": 500,
        "type": "expense",
        "category": "Food",
        "date": "2026-12-28"
    }
    response = client.post("/transactions", json=request_data)
    assert response.status_code == status.HTTP_200_OK


def test_read_transactions():
    response = client.get("/transactions")
    assert response.status_code == status.HTTP_200_OK


def test_read_specific_transactions():
    
    response = client.get("/transactions/99")
    assert response.status_code == status.HTTP_200_OK


def test_update_transaction():
    
    res_data = {
        "title": "Updated",
        "amount": 500
    }
    response = client.put("/transactions/99", json=res_data)
    assert response.status_code == status.HTTP_200_OK


def test_delete_transaction():
    
    response = client.delete("/transactions/99")
    assert response.status_code == status.HTTP_200_OK