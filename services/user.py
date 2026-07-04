from bcrypt import hashpw, gensalt, checkpw
from models.user import User
from fastapi import HTTPException
from sqlmodel import select

def hash_passwords(password: str):
  # gensalt for randomness
  salt = gensalt(rounds=10)
  # hash password
  hash_password = hashpw(password.encode('utf-8'), salt)
  return hash_password.decode('utf-8')
  
def compare_password(plain_text: str, hashed_password: str):
  password_match = checkpw(plain_text.encode('utf-8'), hashed_password.encode('utf-8'))
  return password_match

def register_user_service(user, session):
  
  new_user = User(
    full_name = user.full_name,
    email = user.email,
    password = hash_passwords(user.password )
  )

  session.add(new_user)
  session.commit()
  session.refresh(new_user)
  
  return new_user

def update_user_service(id, user, session):
  db_user = session.get(User, id)
  
  if not user:
    raise HTTPException(status_code=404, detail="No User Found")
  
  db_user.full_name = user.full_name
  db_user.email = user.email
  db_user.password = hash_passwords(user.password)
  
  session.add(db_user)
  session.commit()
  session.refresh(db_user)
  return db_user

def login_service(user, session):
  # find user by email
  statment = select(User).where(User.email == user.email)
  db_user = session.exec(statment).first()
  
  if not db_user:
    raise HTTPException(status_code=401, detail="Invalid email or password")
  
  if not compare_password(user.password, db_user.password):
    return {
      "message": "Invalid username or password"
    }
  
  return {
    "message": "Login Successfull",
    "user": {
      "id": db_user.id,
      "full_name": db_user.full_name,
      "email": db_user.email
    }
  }