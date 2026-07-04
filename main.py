from fastapi import FastAPI
from database import init_db
from controller import user

# Initialize fastapi
app = FastAPI(title="RESTful API")
app.include_router(user.user_router)

@app.on_event("startup")
def on_startup():
  init_db()
