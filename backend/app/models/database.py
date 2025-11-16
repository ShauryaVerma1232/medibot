from sqlalchemy.orm import declarative_base

Base = declarative_base()

# Example ORM model placeholder
from sqlalchemy import Column, Integer, String, Boolean

class UserORM(Base):
    __tablename__ = 'users'
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    full_name = Column(String, nullable=True)
    is_active = Column(Boolean, default=True)
