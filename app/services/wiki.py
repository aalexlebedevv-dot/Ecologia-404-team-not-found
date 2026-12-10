import difflib
from datetime import datetime

import bleach
import markdown
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.models import Article, ArticleRevision, Favorite, Notification, WikiCategory

# Разрешённые HTML-теги после перевода Markdown -> HTML (защита от XSS)
ALLOWED_TAGS = [
    "h1", "h2", "h3", "h4", "p", "br", "strong", "em", "ul", "ol", "li",
    "blockquote", "code", "pre", "a", "hr", "table", "thead", "tbody", "tr", "th", "td",
]
ALLOWED_ATTRS = {
    "a": ["href", "title", "target"],
}


def render_markdown_safe(md_text: str) -> str:
    raw_html = markdown.markdown(md_text or "", extensions=["tables", "fenced_code"])
    return bleach.clean(raw_html, tags=ALLOWED_TAGS, attributes=ALLOWED_ATTRS, strip=True)


def get_wiki_categories(db: Session) -> list[WikiCategory]:
    stmt = select(WikiCategory).order_by(WikiCategory.id)
    return list(db.scalars(stmt).all())


def get_articles(db: Session, category_id: int | None = None) -> list[Article]:
    stmt = (
        select(Article)
        .options(joinedload(Article.category), joinedload(Article.author))
        .order_by(Article.updated_at.desc())
    )
    if category_id:
        stmt = stmt.where(Article.category_id == category_id)
    return list(db.scalars(stmt).all())


def get_article_by_id(db: Session, article_id: int) -> Article | None:
    stmt = (
        select(Article)
        .options(joinedload(Article.category), joinedload(Article.author))
        .where(Article.id == article_id)
    )
    return db.scalar(stmt)


def save_article(
    db: Session,
    *,
    title: str,
    category_id: int,
    body_md: str,
    author_id: int,
    article: Article | None = None,
) -> Article:
    now = datetime.now()
    is_edit = article is not None

    if article is None:
        article = Article(
            title=title,
            category_id=category_id,
            body_md=body_md,
            updated_at=now,
            author_id=author_id,
        )
        db.add(article)
        db.flush()
    else:
        article.title = title
        article.category_id = category_id
        article.body_md = body_md
        article.updated_at = now
        article.author_id = author_id

    # Каждое сохранение создаёт запись в истории версий
    revision = ArticleRevision(
        article_id=article.id,
        body_md=body_md,
        author_id=author_id,
        created_at=now,
    )
    db.add(revision)

    # При редактировании уведомляем тех, у кого статья в избранном (кроме самого автора правки)
    if is_edit:
        fav_stmt = select(Favorite.employee_id).where(
            Favorite.target_type == "article",
            Favorite.target_id == article.id,
            Favorite.employee_id != author_id,
        )
        subscriber_ids = db.scalars(fav_stmt).all()
        for emp_id in subscriber_ids:
            db.add(
                Notification(
                    employee_id=emp_id,
                    text=f"Обновлена статья в избранном: «{article.title}»",
                    link=f"/wiki/{article.id}",
                    is_read=False,
                    created_at=now,
                )
            )

    db.commit()
    db.refresh(article)
    return article


def get_article_revisions(db: Session, article_id: int) -> list[ArticleRevision]:
    stmt = (
        select(ArticleRevision)
        .options(joinedload(ArticleRevision.author))
        .where(ArticleRevision.article_id == article_id)
        .order_by(ArticleRevision.created_at.desc(), ArticleRevision.id.desc())
    )
    return list(db.scalars(stmt).all())


def build_revisions_diff_html(old_md: str, new_md: str, old_label: str, new_label: str) -> str:
    differ = difflib.HtmlDiff(wrapcolumn=60)
    return differ.make_table(
        (old_md or "").splitlines(),
        (new_md or "").splitlines(),
        fromdesc=old_label,
        todesc=new_label,
        context=True,
        numlines=3,
    )


def rollback_article_to_revision(
    db: Session, article: Article, revision_id: int, author_id: int
) -> bool:
    rev = db.scalar(
        select(ArticleRevision).where(
            ArticleRevision.id == revision_id,
            ArticleRevision.article_id == article.id,
        )
    )
    if not rev:
        return False

    save_article(
        db,
        title=article.title,
        category_id=article.category_id,
        body_md=rev.body_md,
        author_id=author_id,
        article=article,
    )
    return True
