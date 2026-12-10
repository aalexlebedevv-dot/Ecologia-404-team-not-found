from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Article, Document, Employee, Favorite

ALLOWED_TARGET_TYPES = {"document", "article", "employee"}

def is_favorite(db: Session, employee_id: int, target_type: str, target_id: int) -> bool:
    stmt = select(Favorite.id).where(
        Favorite.employee_id == employee_id,
        Favorite.target_type == target_type,
        Favorite.target_id == target_id,
    )
    return db.scalar(stmt) is not None

def toggle_favorite(db: Session, employee_id: int, target_type: str, target_id: int) -> bool:
    if target_type not in ALLOWED_TARGET_TYPES:
        raise ValueError("Недопустимый тип объекта для избранного")

    stmt = select(Favorite).where(
        Favorite.employee_id == employee_id,
        Favorite.target_type == target_type,
        Favorite.target_id == target_id,
    )
    existing = db.scalar(stmt)

    if existing:
        db.delete(existing)
        db.commit()
        return False

    fav = Favorite(
        employee_id=employee_id,
        target_type=target_type,
        target_id=target_id,
    )
    db.add(fav)
    db.commit()
    return True

def get_user_favorites_grouped(db: Session, employee_id: int) -> dict:
    favs = list(
        db.scalars(
            select(Favorite)
            .where(Favorite.employee_id == employee_id)
            .order_by(Favorite.id.desc())
        ).all()
    )

    doc_ids = [f.target_id for f in favs if f.target_type == "document"]
    art_ids = [f.target_id for f in favs if f.target_type == "article"]
    emp_ids = [f.target_id for f in favs if f.target_type == "employee"]

    documents = list(db.scalars(select(Document).where(Document.id.in_(doc_ids))).all()) if doc_ids else []
    articles = list(db.scalars(select(Article).where(Article.id.in_(art_ids))).all()) if art_ids else []
    employees = list(db.scalars(select(Employee).where(Employee.id.in_(emp_ids))).all()) if emp_ids else []

    return {
        "documents": documents,
        "articles": articles,
        "employees": employees,
        "total": len(documents) + len(articles) + len(employees),
    }

