from sqlmodel import SQLModel, Field, Relationship
from typing import Optional
from models.user import User


class Profile(SQLModel, table=True):
  id: int = Field(default=None, primary_key=True)
  
  username: str
  address: str
  
  user_id: int = Field(default=None, foreign_key="user.id", unique=True) # unique=True prevents double profiles for a user.id
  user: Optional[User] = Relationship(back_populates="profile")
  