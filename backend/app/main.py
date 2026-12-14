from contextlib import asynccontextmanager
from pathlib import Path
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from starlette.responses import JSONResponse
from .database import engine, SessionLocal, metadata
from . import tables  # noqa: F401  (registers all tables)
from .seed import seed
from .routers import auth, modules, extra
from .rate_limit import api_rate_limiter


@asynccontextmanager
async def lifespan(app):
    metadata.create_all(engine)          # creates the MySQL tables if they do not exist
    with SessionLocal() as db:
        seed(db)                         # sample data only on an empty database
        db.commit()
    yield


app = FastAPI(title="Gram Panchayat Management System", version="1.0", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:3000", "http://localhost:5173"],
                   allow_methods=["*"], allow_headers=["*"])


@app.middleware("http")
async def limit_api_requests(request: Request, call_next):
    path = request.url.path
    if not path.startswith("/api/"):
        return await call_next(request)

    method = request.method.upper()
    if path == "/api/auth/login" and method == "POST":
        scope, limit = "POST:/api/auth/login", 10
    else:
        parts = path.strip("/").split("/")
        family = "/".join(parts[:2]) if len(parts) >= 2 else "api"
        limit = 60 if method in {"POST", "PUT", "PATCH", "DELETE"} else 120
        if family == "api/auth":
            limit = 60
        scope = method + ":" + family

    # Use the socket peer address; client-supplied forwarding headers are not trusted.
    client_ip = request.client.host if request.client else "unknown"
    retry_after = api_rate_limiter.retry_after(client_ip, scope, limit, 60)
    if retry_after is not None:
        return JSONResponse(
            status_code=429,
            content={"detail": "Too many requests. Try again shortly."},
            headers={"Retry-After": str(retry_after), "Cache-Control": "no-store"},
        )
    return await call_next(request)


app.include_router(auth.router)
app.include_router(modules.router)
app.include_router(extra.router)

FRONTEND = Path(__file__).resolve().parents[2] / "frontend"
if FRONTEND.exists():  # the screen is served at http://localhost:8000/
    app.mount("/", StaticFiles(directory=FRONTEND, html=True), name="frontend")
