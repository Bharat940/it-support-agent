import os
import sys
import asyncio

if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

from fastapi import FastAPI, Request
from fastapi.responses import RedirectResponse
from starlette.middleware.sessions import SessionMiddleware
from starlette.middleware.base import BaseHTTPMiddleware
from contextlib import asynccontextmanager

from fastapi.staticfiles import StaticFiles
from .database import create_db_and_tables, seed_data
from .routers import auth, users, agent

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Try creating tables, but ignore if they already exist (common race condition in workers)
    try:
        create_db_and_tables()
        seed_data()
    except Exception as e:
        print(f"Skipping DB init: {e}")
    yield

app = FastAPI(lifespan=lifespan)

@app.get("/admin")
async def admin_root():
    return RedirectResponse(url="/admin/users")

class RequireLoginMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        # Only enforce login for admin routes (except the login page itself)
        if request.url.path.startswith("/admin") and request.url.path != "/admin/login":
            if not request.session.get("user"):
                return RedirectResponse(url="/admin/login", status_code=303)
        return await call_next(request)

app.add_middleware(RequireLoginMiddleware)
app.add_middleware(SessionMiddleware, secret_key=os.getenv("SECRET_KEY", "fallback-secret-key-for-dev"))

# Admin Panel Routers
app.include_router(auth.router, prefix="/admin")
app.include_router(users.router, prefix="/admin")

# Agent API Router (used by React via WebSocket)
app.include_router(agent.router)

# Mount frontend static files last so they don't shadow API/Admin routes
if os.path.exists("frontend/dist"):
    app.mount("/", StaticFiles(directory="frontend/dist", html=True), name="static")
