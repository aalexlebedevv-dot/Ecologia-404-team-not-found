from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.db import get_db
from app.deps import get_current_user
from app.models import Employee
from app.services.search import search_all

router = APIRouter(prefix="/search", tags=["search"])
templates = Jinja2Templates(directory="app/templates")


@router.get("", response_class=HTMLResponse)
def search_page(
    request: Request,
    q: str = "",
    db: Session = Depends(get_db),
    current_user: Employee = Depends(get_current_user),
):
    is_htmx = bool(request.headers.get("HX-Request"))
    # Для модального окна Ctrl+K берём по 5 результатов на группу, для полной страницы — по 20
    limit = 5 if is_htmx else 20
    results = search_all(db, query=q, limit_per_group=limit)

    context = {
        "current_user": current_user,
        "q": q,
        "results": results,
    }

    if is_htmx:
        return templates.TemplateResponse(
            request=request,
            name="search/partials/modal_results.html",
            context=context,
        )

    return templates.TemplateResponse(
        request=request,
        name="search/index.html",
        context=context,
    )
