from fastapi import APIRouter, Depends
from sqlmodel import Session
from models.user import User
from pydantic import BaseModel
from Authentication.get_current_user import CheckRole
from services.order import create_order_service, get_user_orders, create_category, get_category_list, get_order_category
from database import get_session
from typing import Annotated, List

sessionDep = Annotated[Session, Depends(get_session)]

order_route = APIRouter(
  prefix="/orders",
  tags=["orders"],
)

class CreateOrder(BaseModel):
  address: str
  weight: str
  categories_ids: List[str]
  
class OrderResponse(BaseModel):
  id: int
  user_id: int
  weight: str
  address: str
  
class CategoryClass(BaseModel):
  name: str
  
@order_route.post("/")
def create_order(create_order: CreateOrder, session: sessionDep, current_user: User = Depends(CheckRole(["user"]))):
  print("Current user", current_user)
  return create_order_service(create_order, session, user=current_user)

@order_route.get("/")
def get_order_list(session: sessionDep, current_user: User = Depends(CheckRole(["user", "admin"]))):
  
  # print("Current user", current_user)
  
  return get_user_orders(current_user, session)

@order_route.post("/categories")
def create_category_function(category: CategoryClass, session: sessionDep, current_user: User = Depends(CheckRole(["user"]))):
  return create_category(category.name, session)

@order_route.get("/categories-list")
def get_category_list_function(session: sessionDep):
  return get_category_list(session)

@order_route.get("/order-categories")
def order_category(session: sessionDep):
  return get_order_category(session)