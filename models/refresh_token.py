from sqlmodel import SQLModel, Field, Relationship

class RefreshToken(SQLModel, table=True):
  id: int = Field(default=None, primary_key=True)
  refresh_token: str
  
  user_id: str