from fastapi import APIRouter, Depends
from pydantic import BaseModel
from typing import List, Optional
from ..dependencies import get_token_header
from ..services.publisher_service import PublisherService

router = APIRouter(
    prefix="/posts",
    tags=["posts"],
    dependencies=[Depends(get_token_header)],
    responses={404: {"description": "Not found"}},
)

class XPost(BaseModel):
    text: str
    access_token: str
    media_ids: Optional[List[str]] = None

class FacebookPost(BaseModel):
    text: str
    page_id: str
    page_access_token: str

class FacebookPhotoPost(BaseModel):
    caption: str
    image_url: str
    page_id: str
    page_access_token: str

@router.post("/x")
async def post_to_x(post: XPost):
    """
    Publish a text post to X.com.
    """
    publisher_service = PublisherService()
    result = await publisher_service.post_to_x(
        access_token=post.access_token,
        text=post.text,
        media_ids=post.media_ids
    )
    return result

@router.post("/facebook")
async def post_to_facebook(post: FacebookPost):
    """
    Publish a text post to a Facebook Page.
    """
    publisher_service = PublisherService()
    result = await publisher_service.post_to_facebook_page(
        page_id=post.page_id,
        page_access_token=post.page_access_token,
        text=post.text
    )
    return result

@router.post("/facebook/photo")
async def post_photo_to_facebook(post: FacebookPhotoPost):
    """
    Publish a photo post to a Facebook Page.
    """
    publisher_service = PublisherService()
    result = await publisher_service.post_photo_to_facebook_page(
        page_id=post.page_id,
        page_access_token=post.page_access_token,
        caption=post.caption,
        image_url=post.image_url
    )
    return result

@router.post("/")
async def create_post():
    """
    Create and schedule a new post for distribution.
    """
    return {"message": "Post created and scheduled."}

@router.get("/{post_id}")
async def get_post_status(post_id: int):
    """
    Get the status of a scheduled post.
    """
    return {"post_id": post_id, "status": "pending"}
