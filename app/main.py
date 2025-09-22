# app/main.py
from fastapi import FastAPI
from .routers.book_routes import router as book_router
from .models.book_model import init_db
from .middleware.rate_limiter import IPRateLimiter
import os

def create_app():
    app = FastAPI(title="Librería - Optimizada")
    # inicializar BD (solo demo)
    init_db()
    app.add_middleware(IPRateLimiter, limit=int(os.getenv("RATE_LIMIT", 100)), window=int(os.getenv("RATE_WINDOW", 60)))
    app.include_router(book_router)
    return app

app = create_app()
