from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session, joinedload

from app.models import Article, Document, Employee


def search_all(db: Session, query: str, limit_per_group: int = 5) -> dict:
    q = (query or "").strip()
    if not q:
        return {"employees": [], "documents": [], "articles": [], "total": 0}

    ts_query = func.plainto_tsquery("russian", q)
    like_pattern = f"%{q}%"

    # 1. Поиск по сотрудникам (ФИО, должность, email)
    emp_vector = func.to_tsvector(
        "russian",
        func.coalesce(Employee.full_name, "")
        + " "
        + func.coalesce(Employee.position, "")
        + " "
        + func.coalesce(Employee.email, ""),
    )
    emp_stmt = (
        select(Employee)
        .options(joinedload(Employee.department))
        .where(
            or_(
                emp_vector.op("@@")(ts_query),
                Employee.full_name.ilike(like_pattern),  # страховка для неполных слов (напр. "Смирн")
            )
        )
        .order_by(func.ts_rank(emp_vector, ts_query).desc(), Employee.full_name)
        .limit(limit_per_group)
    )
    employees = list(db.scalars(emp_stmt).all())

    # 2. Поиск по документам (название, описание, текст)
    doc_vector = func.to_tsvector(
        "russian",
        func.coalesce(Document.title, "")
        + " "
        + func.coalesce(Document.description, "")
        + " "
        + func.coalesce(Document.content_text, ""),
    )
    doc_stmt = (
        select(Document)
        .options(joinedload(Document.category))
        .where(
            or_(
                doc_vector.op("@@")(ts_query),
                Document.title.ilike(like_pattern),
            )
        )
        .order_by(func.ts_rank(doc_vector, ts_query).desc(), Document.views.desc())
        .limit(limit_per_group)
    )
    documents = list(db.scalars(doc_stmt).all())

    # 3. Поиск по статьям Wiki (заголовок и текст)
    art_vector = func.to_tsvector(
        "russian",
        func.coalesce(Article.title, "") + " " + func.coalesce(Article.body_md, ""),
    )
    art_stmt = (
        select(Article)
        .options(joinedload(Article.category))
        .where(
            or_(
                art_vector.op("@@")(ts_query),
                Article.title.ilike(like_pattern),
            )
        )
        .order_by(func.ts_rank(art_vector, ts_query).desc(), Article.updated_at.desc())
        .limit(limit_per_group)
    )
    articles = list(db.scalars(art_stmt).all())

    total = len(employees) + len(documents) + len(articles)
    return {
        "employees": employees,
        "documents": documents,
        "articles": articles,
        "total": total,
    }
