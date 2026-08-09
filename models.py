from database import Base
from sqlalchemy import Column, ForeignKey, Integer, String,Float,Date
class Transaction(Base):
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True)
    amount = Column(Float, index=True)
    transaction_type = Column(String, index=True)
    category = Column(String, index=True)
    transaction_date = Column(Date, index=True)
    owner_id = Column(Integer, ForeignKey("users.id"))  


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True)
    username = Column(String, unique=True, index=True)
    hashed_password = Column(String)
   