from sqlmodel import SQLModel, Field, Relationship
from typing import Optional, List
from models.user import User
from models.order_category import OrderCategory


class Order(SQLModel, table=True):
  id: int = Field(default=None, primary_key=True)
  
  weight: str
  address: str
  
  user_id: int = Field(default=None, foreign_key="user.id")
  user: Optional[User] = Relationship(back_populates="orders")
  
  categories: List["Category"] = Relationship(back_populates="orders", link_model=OrderCategory)
  