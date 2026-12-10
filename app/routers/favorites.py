from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.db import get_db
from app.deps import get_current_user
from app.models import Employee
from app.services.favorites import (
    ALLOWED_TARGET_TYPES,
    get_user_favorites_grouped,
    toggle_favorite,
)

router = APIRouter(prefix="/favorites", tags=["favorites"])
templates = Jinja2Templates(directory="app/templates")


@router.get("", response_class=HTMLResponse)
def favorites_page(
    request: Request,
    db: Session = Depends(get_db),
    current_user: Employee = Depends(get_current_user),
):
    grouped = get_user_favorites_grouped(db, current_user.id)
    return templates.TemplateResponse(
        request=request,
        name="favorites/index.html",
        context={
            "current_user": current_user,
            "favorites": grouped,
        },
    )


@router.post("/toggle/{target_type}/{target_id}", response_class=HTMLResponse)
def favorite_toggle_htmx(
    target_type: str,
    target_id: int,
    request: Request,
    db: Session = Depends(get_db),
    current_user: Employee = Depends(get_current_user),
):
    if target_type not in ALLOWED_TARGET_TYPES:
        raise HTTPException(status_code=400, detail="Неверный тип объекта")

    is_fav = toggle_favorite(db, current_user.id, target_type, target_id)
    return templates.TemplateResponse(
        request=request,
        name="favorites/partials/star_button.html",
        context={
            "target_type": target_type,
            "target_id": target_id,
            "is_favorite": is_fav,
        },
    )
