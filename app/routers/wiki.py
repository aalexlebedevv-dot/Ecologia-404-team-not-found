from fastapi import APIRouter, Depends, Form, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.db import get_db
from app.deps import get_current_user, require_admin
from app.models import Employee
from app.services.wiki import (
    build_revisions_diff_html,
    get_article_by_id,
    get_article_revisions,
    get_articles,
    get_wiki_categories,
    render_markdown_safe,
    rollback_article_to_revision,
    save_article,
)

router = APIRouter(prefix="/wiki", tags=["wiki"])
templates = Jinja2Templates(directory="app/templates")


@router.get("", response_class=HTMLResponse)
def wiki_list(
    request: Request,
    category_id: int | None = None,
    db: Session = Depends(get_db),
    current_user: Employee = Depends(get_current_user),
):
    categories = get_wiki_categories(db)
    articles = get_articles(db, category_id=category_id)
    context = {
        "current_user": current_user,
        "categories": categories,
        "articles": articles,
        "selected_category_id": category_id,
    }
    if request.headers.get("HX-Request"):
        return templates.TemplateResponse(
            request=request,
            name="wiki/partials/list.html",
            context=context,
        )

    return templates.TemplateResponse(
        request=request,
        name="wiki/index.html",
        context=context,
    )


@router.get("/new", response_class=HTMLResponse)
def wiki_new_form(
    request: Request,
    db: Session = Depends(get_db),
    current_user: Employee = Depends(require_admin),
):
    categories = get_wiki_categories(db)
    return templates.TemplateResponse(
        request=request,
        name="wiki/form.html",
        context={
            "current_user": current_user,
            "categories": categories,
            "article": None,
        },
    )


@router.post("/new")
def wiki_create(
    title: str = Form(...),
    category_id: int = Form(...),
    body_md: str = Form(...),
    db: Session = Depends(get_db),
    current_user: Employee = Depends(require_admin),
):
    article = save_article(
        db,
        title=title.strip(),
        category_id=category_id,
        body_md=body_md,
        author_id=current_user.id,
    )
    return RedirectResponse(url=f"/wiki/{article.id}", status_code=303)


@router.get("/{article_id}", response_class=HTMLResponse)
def wiki_detail(
    article_id: int,
    request: Request,
    db: Session = Depends(get_db),
    current_user: Employee = Depends(get_current_user),
):
    article = get_article_by_id(db, article_id)
    if not article:
        raise HTTPException(status_code=404, detail="Статья не найдена")

    body_html = render_markdown_safe(article.body_md)
    return templates.TemplateResponse(
        request=request,
        name="wiki/detail.html",
        context={
            "current_user": current_user,
            "article": article,
            "body_html": body_html,
        },
    )


@router.get("/{article_id}/edit", response_class=HTMLResponse)
def wiki_edit_form(
    article_id: int,
    request: Request,
    db: Session = Depends(get_db),
    current_user: Employee = Depends(require_admin),
):
    article = get_article_by_id(db, article_id)
    if not article:
        raise HTTPException(status_code=404, detail="Статья не найдена")

    categories = get_wiki_categories(db)
    return templates.TemplateResponse(
        request=request,
        name="wiki/form.html",
        context={
            "current_user": current_user,
            "categories": categories,
            "article": article,
        },
    )


@router.post("/{article_id}/edit")
def wiki_update(
    article_id: int,
    title: str = Form(...),
    category_id: int = Form(...),
    body_md: str = Form(...),
    db: Session = Depends(get_db),
    current_user: Employee = Depends(require_admin),
):
    article = get_article_by_id(db, article_id)
    if not article:
        raise HTTPException(status_code=404, detail="Статья не найдена")

    save_article(
        db,
        title=title.strip(),
        category_id=category_id,
        body_md=body_md,
        author_id=current_user.id,
        article=article,
    )
    return RedirectResponse(url=f"/wiki/{article.id}", status_code=303)


@router.get("/{article_id}/history", response_class=HTMLResponse)
def wiki_history(
    article_id: int,
    request: Request,
    old_id: int | None = None,
    new_id: int | None = None,
    db: Session = Depends(get_db),
    current_user: Employee = Depends(get_current_user),
):
    article = get_article_by_id(db, article_id)
    if not article:
        raise HTTPException(status_code=404, detail="Статья не найдена")

    revisions = get_article_revisions(db, article_id)

    # По умолчанию сравниваем две последние версии (если их >= 2)
    if len(revisions) >= 2 and (old_id is None or new_id is None):
        new_rev = revisions[0]
        old_rev = revisions[1]
        old_id = old_rev.id
        new_id = new_rev.id
    else:
        rev_map = {r.id: r for r in revisions}
        old_rev = rev_map.get(old_id) if old_id else None
        new_rev = rev_map.get(new_id) if new_id else None

    diff_table = None
    if old_rev and new_rev:
        diff_table = build_revisions_diff_html(
            old_rev.body_md,
            new_rev.body_md,
            f"Версия #{old_rev.id} ({old_rev.created_at.strftime('%d.%m.%Y %H:%M')})",
            f"Версия #{new_rev.id} ({new_rev.created_at.strftime('%d.%m.%Y %H:%M')})",
        )

    return templates.TemplateResponse(
        request=request,
        name="wiki/history.html",
        context={
            "current_user": current_user,
            "article": article,
            "revisions": revisions,
            "diff_table": diff_table,
            "old_id": old_id,
            "new_id": new_id,
        },
    )


@router.post("/{article_id}/rollback/{revision_id}")
def wiki_rollback(
    article_id: int,
    revision_id: int,
    db: Session = Depends(get_db),
    current_user: Employee = Depends(require_admin),
):
    article = get_article_by_id(db, article_id)
    if not article:
        raise HTTPException(status_code=404, detail="Статья не найдена")

    ok = rollback_article_to_revision(db, article, revision_id, current_user.id)
    if not ok:
        raise HTTPException(status_code=404, detail="Версия не найдена")

    return RedirectResponse(url=f"/wiki/{article.id}", status_code=303)
