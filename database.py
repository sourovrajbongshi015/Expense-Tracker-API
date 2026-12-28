from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

SQLALCHEMY_DATABASE_URL = "postgresql+psycopg://postgres:1518321086@localhost:5432/TodoApplicationDatabase"
engine=create_engine(SQLALCHEMY_DATABASE_URL)

SessionLocal= sessionmaker(
    autoflush=False,
    autocommit=False,
    bind=engine
)

Base = declarative_base()