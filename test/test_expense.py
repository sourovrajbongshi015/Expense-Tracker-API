from test.test_main import client
from main import app
from fastapi import status
from router.auth import get_current_user
from database import SessionLocal
from models import TRANSACTIONS
from datetime import date


def override_get_current_user():
    return {
        'id': 1,
        'username': 'testuser'
    }


app.dependency_overrides[get_current_user] = override_get_current_user


def create_test_transaction():
    db = SessionLocal()

    transaction = TRANSACTIONS(
        title='Testing',
        amount=500,
        type='expense',
        category='Food',
        date=date(2026, 12, 28),
        owner_id=1
    )

    db.add(transaction)
    db.commit()
    db.refresh(transaction)

    transaction_id = transaction.id
    db.close()

    return transaction_id


def test_read_transactions():
    response = client.get('/transactions')

    assert response.status_code == status.HTTP_200_OK


def test_read_specific_transactions():
    transaction_id = create_test_transaction()

    response = client.get(f'/transactions/{transaction_id}')

    assert response.status_code == status.HTTP_200_OK
    assert response.json()['id'] == transaction_id


def test_create_transaction():
    request_data = {
        'title': 'Testing',
        'amount': 500,
        'type': 'expense',
        'category': 'Food',
        'date': '2026-12-28'
    }

    response = client.post('/transactions', json=request_data)

    assert response.status_code == status.HTTP_200_OK
    assert response.json()['title'] == 'Testing'
    assert response.json()['amount'] == 500


def test_update_transaction():
    transaction_id = create_test_transaction()

    request_data = {
        'title': 'Updated'
    }

    response = client.put(
        f'/transactions/{transaction_id}',
        json=request_data
    )

    assert response.status_code == status.HTTP_200_OK


def test_delete_transaction():
    transaction_id = create_test_transaction()

    response = client.delete(
        f'/transactions/{transaction_id}'
    )

    assert response.status_code == status.HTTP_200_OK

    db = SessionLocal()
    transaction = db.query(TRANSACTIONS).filter(
        TRANSACTIONS.id == transaction_id
    ).first()

    assert transaction is None
    db.close()