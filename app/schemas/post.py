from pydantic import BaseModel
from typing import List

class PostBase(BaseModel):
    content_text: str
    media_url: str
    platforms: List[str]

class PostCreate(PostBase):
    pass

class Post(PostBase):
    id: int
    status: str

    class Config:
        from_attributes = True
