from dotenv import load_dotenv
from fastapi_mail import ConnectionConfig, FastMail, MessageSchema, MessageType
from os import getenv
from pydantic import BaseModel, NameEmail
from typing import List


load_dotenv()

config = ConnectionConfig(
    MAIL_USERNAME=getenv("EMAIL_USER", ""),
    MAIL_PASSWORD=getenv("APP_PASSWORD", ""),
    MAIL_PORT=465,
    MAIL_SERVER="smtp.gmail.com",
    MAIL_FROM=getenv("EMAIL_USER", ""),
    MAIL_SSL_TLS=True,
    MAIL_STARTTLS=False,
    MAIL_FROM_NAME="Admin",
)

class EmailSchema(BaseModel):
  recipients: List[NameEmail]
  subject: str
  body: str


async def send_mail(emailDetails: EmailSchema):
  email_service = FastMail(config)
  
  message = MessageSchema(
    recipients=emailDetails.recipients,
    subject=emailDetails.subject,
    body=emailDetails.body,
    subtype=MessageType.plain
  )
  
  return await email_service.send_message(message)