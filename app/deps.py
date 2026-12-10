from fastapi import Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import Employee

# Временная заглушка до того, как напарник зальёт JWT-авторизацию:
# возвращает первого администратора из базы
def get_current_user(db: Session = Depends(get_db)) -> Employee:
    user = db.scalar(select(Employee).order_by(Employee.id).limit(1))
    if not user:
        raise HTTPException(status_code=401, detail="Сначала запустите python -m scripts.seed")
    return user

def require_admin(current_user: Employee = Depends(get_current_user)) -> Employee:
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Требуются права администратора")
    return current_user
