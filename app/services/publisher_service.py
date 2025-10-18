import httpx
import asyncio
from authlib.integrations.httpx_client import OAuth1Client
from ..config import settings

class PublisherService:
    async def upload_media_to_x(self, oauth_token: str, oauth_token_secret: str, file_bytes: bytes, media_type: str):
        """
        Uploads an image to X.com using OAuth 1.0a.
        """
        upload_url = "https://upload.twitter.com/1.1/media/upload.json"
        
        client = OAuth1Client(
            client_id=settings.X_CONSUMER_KEY,
            client_secret=settings.X_CONSUMER_SECRET,
            token=oauth_token,
            token_secret=oauth_token_secret
        )

        files = {'media': (None, file_bytes, media_type)}
        
        response = await client.post(upload_url, files=files)
        response.raise_for_status()
        
        return response.json()['media_id_string']

    async def upload_video_to_x(self, oauth_token: str, oauth_token_secret: str, file_bytes: bytes, media_type: str):
        """
        Uploads a video to X.com using OAuth 1.0a.
        Handles INIT, APPEND, FINALIZE, and STATUS polling.
        """
        client = OAuth1Client(
            client_id=settings.X_CONSUMER_KEY,
            client_secret=settings.X_CONSUMER_SECRET,
            token=oauth_token,
            token_secret=oauth_token_secret
        )

        # 1. INIT
        init_url = "https://upload.twitter.com/1.1/media/upload.json"
        init_params = {
            "command": "INIT",
            "media_type": media_type,
            "total_bytes": len(file_bytes),
            "media_category": "tweet_video" # Or tweet_gif
        }
        init_response = await client.post(init_url, params=init_params)
        init_response.raise_for_status()
        media_id = init_response.json()['media_id_string']
        print(f"X.com Video Upload INIT: media_id={media_id}")

        # 2. APPEND
        append_url = "https://upload.twitter.com/1.1/media/upload.json"
        chunk_size = 1024 * 1024 # 1MB chunks
        for i in range(0, len(file_bytes), chunk_size):
            chunk = file_bytes[i:i + chunk_size]
            append_params = {
                "command": "APPEND",
                "media_id": media_id,
                "segment_index": i // chunk_size
            }
            files = {'media': chunk}
            append_response = await client.post(append_url, params=append_params, files=files)
            append_response.raise_for_status()
            print(f"X.com Video Upload APPEND: segment_index={i // chunk_size}")

        # 3. FINALIZE
        finalize_url = "https://upload.twitter.com/1.1/media/upload.json"
        finalize_params = {
            "command": "FINALIZE",
            "media_id": media_id
        }
        finalize_response = await client.post(finalize_url, params=finalize_params)
        finalize_response.raise_for_status()
        print(f"X.com Video Upload FINALIZE: response={finalize_response.json()}")

        # 4. STATUS (Polling)
        status_url = "https://upload.twitter.com/1.1/media/upload.json"
        status_params = {
            "command": "STATUS",
            "media_id": media_id
        }
        processing_info = finalize_response.json().get('processing_info')
        if processing_info:
            state = processing_info['state']
            while state == 'pending' or state == 'in_progress':
                await asyncio.sleep(processing_info.get('check_after_secs', 1))
                status_response = await client.get(status_url, params=status_params)
                status_response.raise_for_status()
                processing_info = status_response.json().get('processing_info')
                if not processing_info:
                    break
                state = processing_info['state']
                print(f"X.com Video Upload STATUS: state={state}")
            
            if state == 'failed':
                raise Exception(f"Video processing failed: {processing_info.get('error', {}).get('message', 'Unknown error')}")
        
        return media_id

    async def post_to_x(self, access_token: str, text: str, media_ids: list[str] = None):
        """
        Publishes a text tweet to X.com.
        """
        tweet_url = "https://api.twitter.com/2/tweets"
        headers = {
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json",
        }
        payload = {"text": text}
        if media_ids:
            payload["media"] = {"media_ids": media_ids}

        async with httpx.AsyncClient() as client:
            response = await client.post(tweet_url, headers=headers, json=payload)
        
        response.raise_for_status()
        return response.json()

    async def post_to_facebook_page(self, page_id: str, page_access_token: str, text: str):
        """
        Publishes a text post to a Facebook Page.
        """
        feed_url = f"https://graph.facebook.com/v20.0/{page_id}/feed"
        params = {
            "message": text,
            "access_token": page_access_token,
        }

        async with httpx.AsyncClient() as client:
            response = await client.post(feed_url, params=params)
        
        response.raise_for_status()
        return response.json()

    async def post_photo_to_facebook_page(self, page_id: str, page_access_token: str, caption: str, image_url: str):
        """
        Publishes a photo post to a Facebook Page.
        """
        photos_url = f"https://graph.facebook.com/v20.0/{page_id}/photos"
        params = {
            "url": image_url,
            "caption": caption,
            "access_token": page_access_token,
        }

        async with httpx.AsyncClient() as client:
            response = await client.post(photos_url, params=params)
        
        response.raise_for_status()
        return response.json()

    def publish(self, post):
        # This is a placeholder for the more generic publishing logic
        # that we can implement later.
        print(f"Publishing post: {post}")
        return {"status": "published"}
