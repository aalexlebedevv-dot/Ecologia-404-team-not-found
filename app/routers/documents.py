from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.db import get_db
from app.deps import get_current_user
from app.models import Employee
from app.services.documents import (
    get_document_and_increment_views,
    get_document_categories,
    get_documents,
)

router = APIRouter(prefix="/documents", tags=["documents"])
templates = Jinja2Templates(directory="app/templates")


@router.get("", response_class=HTMLResponse)
def documents_list(
    request: Request,
    category_id: int | None = None,
    db: Session = Depends(get_db),
    current_user: Employee = Depends(get_current_user),
):
    categories = get_document_categories(db)
    documents = get_documents(db, category_id=category_id)
    context = {
        "current_user": current_user,
        "categories": categories,
        "documents": documents,
        "selected_category_id": category_id,
    }

    # HTMX-запрос (клик по фильтру категории) — отдаём только кусок списка
    if request.headers.get("HX-Request"):
        return templates.TemplateResponse(
            request=request,
            name="documents/partials/list.html",
            context=context,
        )

    return templates.TemplateResponse(
        request=request,
        name="documents/index.html",
        context=context,
    )


@router.get("/{doc_id}", response_class=HTMLResponse)
def document_detail(
    doc_id: int,
    request: Request,
    db: Session = Depends(get_db),
    current_user: Employee = Depends(get_current_user),
):
    doc = get_document_and_increment_views(db, doc_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Документ не найден")

    return templates.TemplateResponse(
        request=request,
        name="documents/detail.html",
        context={
            "current_user": current_user,
            "doc": doc,
        },
    )
