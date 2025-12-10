from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class PostIn(BaseModel):
	owner_id: int
	text: str
	author_id: Optional[int] = None


class PostOut(BaseModel):
	id: int
	owner_id: int
	text: str
	created_at: datetime
	author_id: Optional[int] = None 