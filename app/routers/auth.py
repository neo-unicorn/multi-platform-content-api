import secrets
import hashlib
import base64
from urllib.parse import urlencode
import httpx

from fastapi import APIRouter, Depends, Request, HTTPException
from fastapi.responses import RedirectResponse
from ..dependencies import get_token_header
from ..config import settings
from ..services.auth_service import AuthService

router = APIRouter(
    prefix="/auth",
    tags=["auth"],
    # dependencies=[Depends(get_token_header)], # Temporarily removed for browser-based flow
    responses={404: {"description": "Not found"}},
)

@router.get("/login/{platform}")
async def login(platform: str, request: Request):
    """
    Redirect user to the platform's authentication page.
    """
    auth_service = AuthService()

    if platform == "x":
        auth_url = await auth_service.get_x_auth_url(request)
        return RedirectResponse(url=auth_url)

    elif platform == "facebook":
        # Generate a random state variable for CSRF protection
        state = secrets.token_urlsafe(16)
        request.session['state'] = state # Store in session

        # Construct the authorization URL
        auth_url = "https://www.facebook.com/v20.0/dialog/oauth"
        params = {
            "client_id": settings.FACEBOOK_CLIENT_ID,
            "redirect_uri": str(request.url_for('callback', platform='facebook')),
            "scope": "pages_show_list,pages_read_engagement,pages_manage_posts",
            "state": state,
            "response_type": "code",
        }
        auth_url_with_params = f"{auth_url}?{urlencode(params)}"
        return RedirectResponse(url=auth_url_with_params)

    elif platform == "tiktok":
        state = secrets.token_urlsafe(16)
        request.session['state'] = state

        auth_url = "https://www.tiktok.com/v2/auth/authorize/"
        params = {
            "client_key": settings.TIKTOK_CLIENT_KEY,
            "scope": "aweme.share,aweme.upload",
            "response_type": "code",
            "redirect_uri": str(request.url_for('callback', platform='tiktok')),
            "state": state,
        }
        auth_url_with_params = f"{auth_url}?{urlencode(params)}"
        return RedirectResponse(url=auth_url_with_params)

    return {"message": f"Redirecting to {platform} for authentication."}


@router.get("/callback/{platform}")
async def callback(platform: str, request: Request, code: str | None = None, error: str | None = None, oauth_token: str | None = None, oauth_verifier: str | None = None):
    """
    Handle the callback from the platform after user authentication.
    """
    if error:
        raise HTTPException(status_code=400, detail=f"Error during authentication: {error}")

    token_data = {}
    try:
        auth_service = AuthService()

        if platform == "x":
            token_data = await auth_service.exchange_x_oauth_token(request)
        else:
            if not code:
                raise HTTPException(status_code=400, detail="Missing authorization code")
            
            redirect_uri = str(request.url_for('callback', platform=platform))
            session_state = request.session.pop('state', None)
            query_state = request.query_params.get('state')
            if not session_state or session_state != query_state:
                raise HTTPException(status_code=400, detail="Invalid state or state not found in session.")

            token_data = await auth_service.exchange_code_for_token(
                platform=platform, code=code, redirect_uri=redirect_uri, state=query_state, session_state=session_state
            )

    except httpx.HTTPStatusError as e:
        raise HTTPException(status_code=e.response.status_code, detail=e.response.json())
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    # Redirect to the frontend callback page with token data in the hash
    response_params = {
        "platform": platform,
        **token_data,
    }
    # Filter out None values
    response_params = {k: v for k, v in response_params.items() if v is not None}
    
    redirect_url = f"/callback.html#{urlencode(response_params)}"
    return RedirectResponse(url=redirect_url)
