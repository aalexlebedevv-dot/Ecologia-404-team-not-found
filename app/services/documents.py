from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.models import Document, DocumentCategory


def get_document_categories(db: Session) -> list[DocumentCategory]:
    stmt = select(DocumentCategory).order_by(DocumentCategory.id)
    return list(db.scalars(stmt).all())


def get_documents(db: Session, category_id: int | None = None) -> list[Document]:
    stmt = (
        select(Document)
        .options(joinedload(Document.category))
        .order_by(Document.created_at.desc())
    )
    if category_id:
        stmt = stmt.where(Document.category_id == category_id)
    return list(db.scalars(stmt).all())


def get_document_and_increment_views(db: Session, doc_id: int) -> Document | None:
    stmt = (
        select(Document)
        .options(joinedload(Document.category))
        .where(Document.id == doc_id)
    )
    doc = db.scalar(stmt)
    if not doc:
        return None

    doc.views = (doc.views or 0) + 1
    db.commit()
    db.refresh(doc)
    return doc
