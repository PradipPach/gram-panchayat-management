from contextlib import asynccontextmanager
from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from .database import engine, SessionLocal, metadata
from . import tables  # noqa: F401  (registers all tables)
from .seed import seed
from .routers import auth, modules, extra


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
app.include_router(auth.router)
app.include_router(modules.router)
app.include_router(extra.router)

FRONTEND = Path(__file__).resolve().parents[2] / "frontend"
if FRONTEND.exists():  # the screen is served at http://localhost:8000/
    app.mount("/", StaticFiles(directory=FRONTEND, html=True), name="frontend")
