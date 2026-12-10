from fastapi import APIRouter, Depends, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.db import get_db
from app.deps import require_admin
from app.models import Employee
from app.services.admin_content import (
    create_doc_category,
    create_or_update_document,
    create_wiki_category,
    delete_doc_category,
    delete_document,
    delete_wiki_category,
    get_document_by_id,
    save_uploaded_file,
    update_doc_category,
    update_wiki_category,
)
from app.services.documents import get_document_categories, get_documents
from app.services.wiki import get_wiki_categories

router = APIRouter(prefix="/admin", tags=["admin-content"])
templates = Jinja2Templates(directory="app/templates")


@router.get("/content", response_class=HTMLResponse)
def admin_content_page(
    request: Request,
    db: Session = Depends(get_db),
    current_user: Employee = Depends(require_admin),
):
    return templates.TemplateResponse(
        request=request,
        name="admin/content.html",
        context={
            "request": request,
            "current_user": current_user,
            "doc_categories": get_document_categories(db),
            "documents": get_documents(db),
            "wiki_categories": get_wiki_categories(db),
        },
    )


@router.get("/documents/new", response_class=HTMLResponse)
def admin_doc_new_form(
    request: Request,
    db: Session = Depends(get_db),
    current_user: Employee = Depends(require_admin),
):
    return templates.TemplateResponse(
        request=request,
        name="admin/document_form.html",
        context={
            "current_user": current_user,
            "categories": get_document_categories(db),
            "doc": None,
        },
    )


@router.post("/documents/new")
async def admin_doc_create(
    title: str = Form(...),
    category_id: int = Form(...),
    description: str = Form(""),
    content_text: str = Form(""),
    file: UploadFile | None = File(None),
    db: Session = Depends(get_db),
    current_user: Employee = Depends(require_admin),
):
    file_path = None
    if file and file.filename:
        data = await file.read()
        if data:
            file_path = save_uploaded_file(data, file.filename)

    create_or_update_document(
        db,
        title=title.strip(),
        category_id=category_id,
        description=description.strip(),
        content_text=content_text,
        file_path=file_path,
    )
    return RedirectResponse(url="/admin/content", status_code=303)


@router.get("/documents/{doc_id}/edit", response_class=HTMLResponse)
def admin_doc_edit_form(
    doc_id: int,
    request: Request,
    db: Session = Depends(get_db),
    current_user: Employee = Depends(require_admin),
):
    doc = get_document_by_id(db, doc_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Документ не найден")

    return templates.TemplateResponse(
        request=request,
        name="admin/document_form.html",
        context={
            "current_user": current_user,
            "categories": get_document_categories(db),
            "doc": doc,
        },
    )


@router.post("/documents/{doc_id}/edit")
async def admin_doc_update(
    doc_id: int,
    title: str = Form(...),
    category_id: int = Form(...),
    description: str = Form(""),
    content_text: str = Form(""),
    file: UploadFile | None = File(None),
    db: Session = Depends(get_db),
    current_user: Employee = Depends(require_admin),
):
    doc = get_document_by_id(db, doc_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Документ не найден")

    file_path = None
    if file and file.filename:
        data = await file.read()
        if data:
            file_path = save_uploaded_file(data, file.filename)

    create_or_update_document(
        db,
        title=title.strip(),
        category_id=category_id,
        description=description.strip(),
        content_text=content_text,
        file_path=file_path,
        doc=doc,
    )
    return RedirectResponse(url="/admin/content", status_code=303)


@router.post("/documents/{doc_id}/delete")
def admin_doc_delete(
    doc_id: int,
    db: Session = Depends(get_db),
    current_user: Employee = Depends(require_admin),
):
    doc = get_document_by_id(db, doc_id)
    if doc:
        delete_document(db, doc)
    return RedirectResponse(url="/admin/content", status_code=303)


# --- Категории документов ---
@router.post("/doc-categories")
def admin_create_doc_cat(
    name: str = Form(...),
    db: Session = Depends(get_db),
    current_user: Employee = Depends(require_admin),
):
    if name.strip():
        create_doc_category(db, name.strip())
    return RedirectResponse(url="/admin/content", status_code=303)


@router.post("/doc-categories/{cat_id}/edit")
def admin_update_doc_cat(
    cat_id: int,
    name: str = Form(...),
    db: Session = Depends(get_db),
    current_user: Employee = Depends(require_admin),
):
    if name.strip():
        update_doc_category(db, cat_id, name.strip())
    return RedirectResponse(url="/admin/content", status_code=303)


@router.post("/doc-categories/{cat_id}/delete")
def admin_delete_doc_cat(
    cat_id: int,
    db: Session = Depends(get_db),
    current_user: Employee = Depends(require_admin),
):
    delete_doc_category(db, cat_id)
    return RedirectResponse(url="/admin/content", status_code=303)


# --- Категории Wiki ---
@router.post("/wiki-categories")
def admin_create_wiki_cat(
    name: str = Form(...),
    db: Session = Depends(get_db),
    current_user: Employee = Depends(require_admin),
):
    if name.strip():
        create_wiki_category(db, name.strip())
    return RedirectResponse(url="/admin/content", status_code=303)


@router.post("/wiki-categories/{cat_id}/edit")
def admin_update_wiki_cat(
    cat_id: int,
    name: str = Form(...),
    db: Session = Depends(get_db),
    current_user: Employee = Depends(require_admin),
):
    if name.strip():
        update_wiki_category(db, cat_id, name.strip())
    return RedirectResponse(url="/admin/content", status_code=303)


@router.post("/wiki-categories/{cat_id}/delete")
def admin_delete_wiki_cat(
    cat_id: int,
    db: Session = Depends(get_db),
    current_user: Employee = Depends(require_admin),
):
    delete_wiki_category(db, cat_id)
    return RedirectResponse(url="/admin/content", status_code=303)
