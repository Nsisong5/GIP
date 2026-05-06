from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware
from .config import settings
from .routers import auth, assessment, dashboard

app = FastAPI(title="GrowthIQ", version="0.1.0")

# Middleware for multi-step form session storage
app.add_middleware(SessionMiddleware, secret_key=settings.SECRET_KEY)

# Static files
app.mount("/static", StaticFiles(directory="app/static"), name="static")

# Routers
app.include_router(auth.router)
app.include_router(assessment.router)
app.include_router(dashboard.router)
