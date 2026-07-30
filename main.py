from fastapi import FastAPI
from database import init_db
from controller import user, order, file_upload

# Initialize fastapi
app = FastAPI(title="RESTful API")

app.include_router(user.user_router)
app.include_router(order.order_route)
app.include_router(file_upload.file_upload_route)

@app.on_event("startup")
def on_startup():
  init_db()
