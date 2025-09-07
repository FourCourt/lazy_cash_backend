from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from app.core.config import settings

connect_args = {}  
engine = create_engine(settings.DATABASE_URL, echo=False, future=True, connect_args=connect_args, pool_recycle=280)
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False, future=True)
Base = declarative_base()

