from bcrypt import hashpw, gensalt, checkpw
from models.user import User
from models.profile import Profile
from fastapi import HTTPException
from sqlmodel import select
from jose import jwt, JWTError
import os
from datetime import datetime, timedelta, timezone
from dotenv import load_dotenv
from services.mail import send_mail, EmailSchema
from models.refresh_token import RefreshToken

load_dotenv()

secret_key = os.getenv("AUTH_SECRET") or ""
ALGORITHM = "HS256"


def hash_passwords(password: str):
  salt = gensalt(rounds=10)
  hash_password = hashpw(password.encode("utf-8"), salt)
  return hash_password.decode("utf-8")


def compare_password(plain_text: str, hashed_password: str):
  password_match = checkpw(plain_text.encode("utf-8"), hashed_password.encode("utf-8"))
  return password_match


def _get_secret_key():
  if not secret_key:
    raise HTTPException(status_code=500, detail="AUTH_SECRET is not configured")
  return secret_key


def register_user_service(user, session):
  new_user = User(
    full_name=user.full_name,
    email=user.email,
    password=hash_passwords(user.password)
  )

  new_user.profile = Profile(
    username=user.username,
    address=user.address
  )

  session.add(new_user)
  session.commit()
  session.refresh(new_user)

  return new_user


def rotate_token(token: str, session):
  try:
    user_details = jwt.decode(token=token, key=_get_secret_key(), algorithms=ALGORITHM)
  except JWTError:
    raise HTTPException(status_code=401, detail="Invalid refresh token")

  if user_details.get("type") != "refresh":
    raise HTTPException(status_code=401, detail="Invalid refresh token type")

  db_user = session.get(User, int(user_details["sub"]))
  if not db_user:
    raise HTTPException(status_code=404, detail="User not found")

  stored_tokens = session.exec(
    select(RefreshToken).where(RefreshToken.user_id == str(db_user.id))
  ).all()

  if not any(item.refresh_token == token for item in stored_tokens):
    raise HTTPException(status_code=401, detail="Refresh token not recognized")

  payload = {
    "sub": str(db_user.id),
    "email": db_user.email,
    "role": "user",
    "exp": datetime.now(timezone.utc) + timedelta(minutes=30),
    "full_name": db_user.full_name,
  }

  access_token = jwt.encode(payload, _get_secret_key(), algorithm=ALGORITHM)
  return {
    "access_token": access_token,
    "message": "Token refreshed successfully",
  }


def update_user_service(id, user, session):
  db_user = session.get(User, id)

  if not db_user:
    raise HTTPException(status_code=404, detail="No User Found")

  db_user.full_name = user.full_name
  db_user.email = user.email
  db_user.password = hash_passwords(user.password)

  session.add(db_user)
  session.commit()
  session.refresh(db_user)
  return db_user


async def login_service(user, session):
  statement = select(User).where(User.email == user.email)
  db_user = session.exec(statement).first()

  if not db_user:
    raise HTTPException(status_code=401, detail="Invalid credentials")

  if not compare_password(user.password, db_user.password):
    raise HTTPException(status_code=401, detail="Invalid credentials")

  payload = {
    "sub": str(db_user.id),
    "email": db_user.email,
    "role": "user",
    "exp": datetime.now(timezone.utc) + timedelta(minutes=30),
    "full_name": db_user.full_name,
  }

  access_token = jwt.encode(payload, _get_secret_key(), algorithm=ALGORITHM)

  refresh_payload = {
    "sub": str(db_user.id),
    "type": "refresh",
    "exp": datetime.now(timezone.utc) + timedelta(days=3),
  }

  refresh_token = jwt.encode(refresh_payload, _get_secret_key(), algorithm=ALGORITHM)

  new_session = RefreshToken(
    user_id=str(db_user.id),
    refresh_token=refresh_token,
  )

  session.add(new_session)
  session.commit()
  session.refresh(new_session)

  return {
    "message": "Login successful",
    "access_token": access_token,
    "refresh_token": refresh_token,
    "user_with_profile": db_user.profile,
  }


async def forgot_password_service(email: str, session):
  statement = select(User).where(User.email == email)
  db_user = session.exec(statement).first()

  if not db_user:
    raise HTTPException(status_code=404, detail="User not found")

  reset_payload = {
    "sub": str(db_user.id),
    "email": db_user.email,
    "type": "password_reset",
    "exp": datetime.now(timezone.utc) + timedelta(minutes=15),
  }

  reset_token = jwt.encode(reset_payload, _get_secret_key(), algorithm=ALGORITHM)

  await send_mail(
    EmailSchema(
      recipients=[db_user.email],
      subject="Password reset request",
      body=f"Use this token to reset your password: {reset_token}",
    )
  )

  return {
    "message": "Password reset link has been sent to your email",
  }


def reset_password_service(reset_details, session):
  try:
    user_details = jwt.decode(token=reset_details.token, key=_get_secret_key(), algorithms=ALGORITHM)
  except JWTError:
    raise HTTPException(status_code=401, detail="Invalid or expired reset token")

  if user_details.get("type") != "password_reset":
    raise HTTPException(status_code=401, detail="Invalid reset token type")

  db_user = session.get(User, int(user_details["sub"]))
  if not db_user:
    raise HTTPException(status_code=404, detail="User not found")

  db_user.password = hash_passwords(reset_details.new_password)
  session.add(db_user)
  session.commit()
  session.refresh(db_user)

  return {
    "message": "Password reset successfully",
  }