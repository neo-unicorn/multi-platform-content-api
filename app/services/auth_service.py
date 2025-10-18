import httpx
from authlib.integrations.httpx_client import OAuth1Client
from ..config import settings

class AuthService:
    async def get_x_auth_url(self, request):
        """
        Get the OAuth 1.0a authorization URL for X.com.
        """
        request_token_url = 'https://api.twitter.com/oauth/request_token'
        client = OAuth1Client(
            client_id=settings.X_CONSUMER_KEY,
            client_secret=settings.X_CONSUMER_SECRET,
            redirect_uri=str(request.url_for('callback', platform='x'))
        )
        
        token = await client.fetch_request_token(request_token_url)
        request.session['x_request_token'] = token
        
        auth_url = await client.create_authorization_url('https://api.twitter.com/oauth/authorize')
        return auth_url

    async def exchange_x_oauth_token(self, request):
        """
        Exchange the OAuth 1.0a request token for an access token.
        """
        request_token = request.session.pop('x_request_token', None)
        if not request_token:
            raise Exception("Request token not found in session.")

        client = OAuth1Client(
            client_id=settings.X_CONSUMER_KEY,
            client_secret=settings.X_CONSUMER_SECRET,
            token=request_token['oauth_token'],
            token_secret=request_token['oauth_token_secret']
        )

        access_token_url = 'https://api.twitter.com/oauth/access_token'
        token = await client.fetch_access_token(access_token_url, verifier=request.query_params.get('oauth_verifier'))
        return token

    async def exchange_code_for_token(self, platform: str, code: str, redirect_uri: str, code_verifier: str = None, state: str = None, session_state: str = None):
        if platform == "facebook":
            if state != session_state:
                raise Exception("Invalid state to prevent CSRF")

            # 1. Exchange code for a user access token
            token_url = "https://graph.facebook.com/v20.0/oauth/access_token"
            params = {
                "client_id": settings.FACEBOOK_CLIENT_ID,
                "redirect_uri": redirect_uri,
                "client_secret": settings.FACEBOOK_CLIENT_SECRET,
                "code": code,
            }
            async with httpx.AsyncClient() as client:
                response = await client.get(token_url, params=params)
            response.raise_for_status()
            user_token = response.json()['access_token']

            # 2. Get Page Access Token
            page_accounts_url = f"https://graph.facebook.com/v20.0/me/accounts"
            params = {"access_token": user_token}
            async with httpx.AsyncClient() as client:
                response = await client.get(page_accounts_url, params=params)
            response.raise_for_status()
            accounts_data = response.json()

            if accounts_data['data']:
                first_page = accounts_data['data'][0]
                return {
                    "page_id": first_page['id'],
                    "page_access_token": first_page['access_token'],
                }
            else:
                raise Exception("No pages found for this user.")

        elif platform == "tiktok":
            if state != session_state:
                raise Exception("Invalid state to prevent CSRF")

            token_url = "https://open.tiktokapis.com/v2/oauth/token/"
            data = {
                "client_key": settings.TIKTOK_CLIENT_KEY,
                "client_secret": settings.TIKTOK_CLIENT_SECRET,
                "code": code,
                "grant_type": "authorization_code",
                "redirect_uri": redirect_uri,
            }
            
            async with httpx.AsyncClient() as client:
                response = await client.post(token_url, data=data)
            
            response.raise_for_status()
            return response.json()
            
        # Placeholder for other platforms
        print(f"Exchanging code {code} for an access token from {platform}")
        return {"access_token": "fake-access-token", "refresh_token": "fake-refresh-token"}
