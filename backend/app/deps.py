import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy import select
from .database import get_db
from .tables import users
from .security import read_token
from .access import ROLE_MODULES, READ_ONLY

bearer = HTTPBearer(auto_error=False)


def current_user(cred: HTTPAuthorizationCredentials = Depends(bearer), db=Depends(get_db)):
    if not cred:
        raise HTTPException(401, "Login required")
    try:
        data = read_token(cred.credentials)
    except jwt.PyJWTError:
        raise HTTPException(401, "Session expired, please login again")
    user = db.execute(select(users).where(users.c.id == int(data["sub"]))).first()
    if not user:
        raise HTTPException(401, "User not found")
    return user


def allow(user, module_id: int, write: bool = False):
    """Role check used by every endpoint."""
    if module_id not in ROLE_MODULES.get(user.role, []):
        raise HTTPException(403, "You do not have access to this module")
    if write and module_id in READ_ONLY.get(user.role, []):
        raise HTTPException(403, "View only: you cannot change this module")
