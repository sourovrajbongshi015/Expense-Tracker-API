from database import Base
from sqlalchemy import Column, Integer, String, Float, Boolean, ForeignKey,Date


class USER(Base):

    __tablename__='users'

    id=Column(Integer,primary_key=True,index=True)
    username=Column(String,unique=True, nullable=False)
    email=Column(String, nullable= False)
    hashed_password=Column(String)


class TRANSACTIONS(Base):

    __tablename__='transactions'

    id=Column(Integer,primary_key=True)
    title=Column(String)
    amount=Column(Float)
    type=Column(String)
    category=Column(String)
    date=Column(Date)
    owner_id=Column(Integer,ForeignKey("users.id"))
