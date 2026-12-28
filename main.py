
from fastapi import FastAPI, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field, ConfigDict
from typing import Annotated, Optional, Literal
from datetime import date as Date
import models
from models import TRANSACTIONS
from database import engine, SessionLocal
from fastapi.responses import JSONResponse
from router import auth
from router.auth import get_current_user

app = FastAPI()

models.Base.metadata.create_all(bind=engine)

app.include_router(auth.router)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

db_dependency = Annotated[Session, Depends(get_db)]

user_dependency = Annotated[ dict, Depends(get_current_user)]

class TRANSACTION(BaseModel):
    title: str
    amount: float = Field(gt=0)
    type: Literal['income', 'expense']
    category: str
    date: Date

class TRANSACTIONUPDATE(BaseModel):
    title: Optional[str] = None
    amount: Optional[float] = Field(default=None,gt=0)
    type: Optional[Literal['income', 'expense']] = None
    category: Optional[str] = None
    date: Optional[Date] = None


class TRANSACTIONRESPONSE(BaseModel):
    id: int
    title: str
    amount: float
    type: str
    category: str
    date: Date
    owner_id: int


@app.post('/transactions')
def create_transaction(user: user_dependency,db: db_dependency,new_transaction: TRANSACTION):
    if user is None:
        raise HTTPException(status_code=401,detail='Failed Authentication')

    transaction_models = TRANSACTIONS(**new_transaction.model_dump(),owner_id=user.get('id'))
    db.add(transaction_models)
    db.commit()
    db.refresh(transaction_models)

    return transaction_models


@app.get('/transactions')
def read_transactions(user: user_dependency,db: db_dependency):
    if user is None:
        raise HTTPException(status_code=401,detail='Failed Authentication')

    return db.query(TRANSACTIONS).filter(TRANSACTIONS.owner_id == user.get('id')).all()


@app.get('/transactions/filter')
def filter_transaction(db:db_dependency,user:user_dependency,type:Optional[Literal['income','expense']]=None,category:Optional[str]=None,minimum_amount:Optional[float]=None,maximum_amount:Optional[float]=None):
    if user is None:
        raise HTTPException(status_code=401,detail='Failed Authentication')


    if(minimum_amount is not None and maximum_amount is not None and minimum_amount > maximum_amount):
        raise HTTPException(status_code=400,detail='Minimum amount cannot exceed maximum amount')

    query = db.query(TRANSACTIONS).filter( TRANSACTIONS.owner_id == user.get('id'))

    if type is not None:
        query = query.filter(TRANSACTIONS.type == type)

    if category is not None:
        query = query.filter(TRANSACTIONS.category == category)

    if minimum_amount is not None:
        query = query.filter(TRANSACTIONS.amount >= minimum_amount)

    if maximum_amount is not None:
        query = query.filter(TRANSACTIONS.amount <= maximum_amount)

    return query.all()



@app.get('/transactions/{transaction_id}')
def read_specific_transactions(user:user_dependency,db:db_dependency,transaction_id:int):
    if user is None:
        raise HTTPException(status_code=401,detail="Failed Authentication")
    specific_transactions=db.query(TRANSACTIONS).filter(TRANSACTIONS.owner_id==user.get('id')).filter(TRANSACTIONS.id==transaction_id).first()
    if specific_transactions is not None:
        return specific_transactions
    else:
        raise HTTPException(status_code=404,detail='Transaction Not Found')


@app.put('/transactions/{transaction_id}')
def update_transaction(user:user_dependency,db:db_dependency,transaction_id:int,update_transaction:TRANSACTIONUPDATE):
    if user is None:
        raise HTTPException(status_code=401,detail='Failed Authentication')
    transaction=db.query(TRANSACTIONS).filter(TRANSACTIONS.owner_id==user.get('id')).filter(TRANSACTIONS.id==transaction_id).first()
    if transaction is None:
        raise HTTPException(status_code=404,detail='Transaction Not Found')
    update_data=update_transaction.model_dump(exclude_unset=True)

    for key,value in update_data.items():
        setattr(transaction,key,value)

    db.commit()
    db.refresh(transaction)
    return transaction
    

@app.delete('/transactions/{transaction_id}')
def delete_transaction(user:user_dependency,db:db_dependency,transaction_id:int):
    if user is None:
        raise HTTPException(status_code=401,detail='Failed Authentication')
    transaction=db.query(TRANSACTIONS).filter(TRANSACTIONS.owner_id==user.get('id')).filter(TRANSACTIONS.id == transaction_id).first()
    if transaction is None:
        raise HTTPException(status_code=404,detail='Transaction Not Found')
    db.delete(transaction)
    db.commit()
    return JSONResponse(status_code=200,content={'message':'Transaction Deleted Successfully'})

