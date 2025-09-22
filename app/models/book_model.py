# app/models/book_model.py
from sqlalchemy import Column, Integer, String, Text, Boolean, create_engine
from sqlalchemy.orm import declarative_base
from sqlalchemy.orm import sessionmaker
import os

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./test.db")  # para demo usar sqlite
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class Book(Base):
    __tablename__ = "books"
    id = Column(Integer, primary_key=True, index=True)
    titulo = Column(String(255), index=True, nullable=False)
    autor = Column(String(255), index=True, nullable=True)
    categoria = Column(String(100), index=True, nullable=True)
    descripcion = Column(Text, nullable=True)
    disponible = Column(Boolean, default=True)

def init_db():
    Base.metadata.create_all(bind=engine)
