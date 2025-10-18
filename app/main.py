from fastapi import FastAPI
from starlette.middleware.sessions import SessionMiddleware
from starlette.staticfiles import StaticFiles
from .routers import auth, posts, media
from .config import settings

app = FastAPI()

# Add session middleware
# This is required to store the PKCE code_verifier
app.add_middleware(
    SessionMiddleware,
    secret_key=settings.SECRET_KEY,
)

app.include_router(auth.router)
app.include_router(posts.router)
app.include_router(media.router)

# The root endpoint below is now overshadowed by the StaticFiles mount
# and will not be called for GET "/".
# It's kept here for reference or if you change the mount path.
@app.get("/api")
def read_root():
    return {"message": "Welcome to the Multi-Platform Content Publishing API"}

# Mount the frontend directory at the root
app.mount("/", StaticFiles(directory="frontend", html=True), name="frontend")

# Mount the static uploads directory
app.mount("/static", StaticFiles(directory="static_uploads"), name="static")
