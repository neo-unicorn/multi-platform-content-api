import os
import uuid
from fastapi import APIRouter, Depends, UploadFile, File, Body, Request, HTTPException
from pydantic import BaseModel
from ..dependencies import get_token_header
from ..services.publisher_service import PublisherService

router = APIRouter(
    prefix="/media",
    tags=["media"],
    dependencies=[Depends(get_token_header)],
    responses={404: {"description": "Not found"}},
)

class MediaUploadResponse(BaseModel):
    media_id: str | None = None
    url: str | None = None # Add URL for Facebook

@router.post("/upload/{platform}")
async def upload_media(platform: str, file: UploadFile = File(...), request: Request, oauth_token: str = Body(None), oauth_token_secret: str = Body(None)):
    """
    Upload a media file to the specified platform.
    """
    publisher_service = PublisherService()

    if platform == "x":
        if not oauth_token or not oauth_token_secret:
            raise HTTPException(status_code=400, detail="Missing OAuth 1.0a tokens for X.com media upload.")

        file_bytes = await file.read()
        
        if file.content_type and file.content_type.startswith("video/"):
            media_id = await publisher_service.upload_video_to_x(
                oauth_token=oauth_token,
                oauth_token_secret=oauth_token_secret,
                file_bytes=file_bytes,
                media_type=file.content_type
            )
        else:
            media_id = await publisher_service.upload_media_to_x(
                oauth_token=oauth_token,
                oauth_token_secret=oauth_token_secret,
                file_bytes=file_bytes,
                media_type=file.content_type
            )
        return {"media_id": media_id}

    elif platform == "facebook":
        # Save file locally and return URL
        UPLOAD_DIR = "static_uploads"
        os.makedirs(UPLOAD_DIR, exist_ok=True)
        
        file_extension = file.filename.split(".")[-1] if "." in file.filename else "bin"
        unique_filename = f"{uuid.uuid4()}.{file_extension}"
        file_path = os.path.join(UPLOAD_DIR, unique_filename)

        async with open(file_path, "wb") as f:
            while contents := await file.read(1024 * 1024): # Read in 1MB chunks
                f.write(contents)
        
        # Construct the URL for the saved file
        # Assuming the app is running on http://127.0.0.1:8000
        file_url = f"{request.base_url}static/{unique_filename}"
        return {"url": file_url}

    return {"message": f"Platform {platform} not supported for media upload yet."}
