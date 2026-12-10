from fastapi import Depends, HTTPException, Request
from sqlalchemy.orm import Session
from jose import jwt, JWTError

from app.db import get_db
from app.services.security import SECRET_KEY, ALGORITHM
from app.models.employee import Employee, Role


def get_current_user(request: Request, db: Session = Depends(get_db)) -> Employee:
    token = request.cookies.get("access_token")
    if not token:
        raise HTTPException(status_code=303, headers={"Location": "/login"})
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = int(payload["sub"])
    except (JWTError, KeyError):
        raise HTTPException(status_code=303, headers={"Location": "/login"})
    user = db.query(Employee).get(user_id)
    if not user:
        raise HTTPException(status_code=303, headers={"Location": "/login"})
    return user


def require_admin(current_user: Employee = Depends(get_current_user)) -> Employee:
    if current_user.role != Role.admin:
        raise HTTPException(status_code=403, detail="Требуются права администратора")
    return current_user
