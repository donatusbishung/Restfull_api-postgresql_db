from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
import os
from dotenv import load_dotenv
from jose import jwt
# from models.user import User
from typing import List
from controller.user import RegistrationDetails 

load_dotenv()

secret_key = os.getenv("AUTH_SECRET")
ALGORITHM = ["HS256"]

sec_schema = HTTPBearer()

def get_current_user(value: HTTPAuthorizationCredentials = Depends(sec_schema)):
  
  token = value.credentials
  # sec_schema = value.scheme
  
  if token == None:
    raise HTTPException(status_code=401, detail="No token found")
  
  
  if secret_key == None:
    raise HTTPException(status_code=500, detail="Invalid token or missing secret")
  
  payload = jwt.decode(token, secret_key, algorithms=ALGORITHM)
  
  return payload

class Role(RegistrationDetails):
  role: str
  
class CheckRole():
  def __init__(self, allowed_roles: List[str]):
    self.allowed_roles = allowed_roles
    
  def __call__(self, current_user: Role = Depends(get_current_user)):
    if current_user['role'] not in self.allowed_roles:
      raise HTTPException(status_code=403, detail="Forbidden")
    
    return current_user