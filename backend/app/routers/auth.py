from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import select
from ..database import get_db
from ..tables import users
from ..security import verify_password, make_token
from ..deps import current_user
from ..access import ROLE_MODULES

router = APIRouter(prefix="/api/auth", tags=["auth"])


class LoginIn(BaseModel):
    username: str
    password: str


@router.post("/login")
def login(body: LoginIn, db=Depends(get_db)):
    user = db.execute(select(users).where(users.c.username == body.username.strip().lower())).first()
    if not user or not verify_password(body.password, user.password_hash):
        raise HTTPException(401, "Wrong username or password")
    return {"token": make_token(user.id, user.role), "role": user.role, "name": user.full_name,
            "modules": ROLE_MODULES[user.role]}


@router.get("/me")
def me(user=Depends(current_user)):
    return {"id": user.id, "username": user.username, "name": user.full_name, "role": user.role,
            "modules": ROLE_MODULES[user.role]}
