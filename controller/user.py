from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from models.user import User
from sqlmodel import Session, select
from database import get_session
from typing import Annotated
from services.user import register_user_service, update_user_service, login_service

sessionDep = Annotated[Session, Depends(get_session)]

user_router = APIRouter(
  prefix="/users",
  tags=["users"],
)

class LoginDetails(BaseModel):
  email: str
  password: str
  
class RegistrationDetails(LoginDetails):
  full_name: str
  
# Handle routes with decorators
@user_router.get("/")
def get_users(session: sessionDep):
    statement = select(User)
    users = session.exec(statement).all()
    return users

@user_router.get("/{id}")
def get_user_by_id(id: str, session: sessionDep):
  user = session.get(User, id)
  if not user:
        raise HTTPException(status_code=404, detail="User not found")
  return user

@user_router.post("/register")
def register_user(reg_details: RegistrationDetails, session: sessionDep):
  return register_user_service(reg_details, session)

@user_router.post("/login")
def login(login_details: LoginDetails, session: sessionDep):
  return login_service(login_details, session)

@user_router.put("/{id}")
def update_a_user(id: str, reg_details: RegistrationDetails, session: sessionDep):
  return update_user_service(id, reg_details, session)


@user_router.delete("/{id}")
def remove_user(id: str, session: sessionDep):
  user = session.get(User, id)
  session.delete(user)
  session.commit()
  return "User deleted successfully"
  