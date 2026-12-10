import os
import uuid
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Document, DocumentCategory, WikiCategory

UPLOAD_DIR = "app/static/uploads/documents"

def save_uploaded_file(file_bytes: bytes, original_filename: str) -> str:
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    ext = os.path.splitext(original_filename)[1].lower()
    safe_name = f"{uuid.uuid4().hex}{ext}"
    full_path = os.path.join(UPLOAD_DIR, safe_name)
    with open(full_path, "wb") as f:
        f.write(file_bytes)
    return f"/static/uploads/documents/{safe_name}"

# --- Документы ---
def get_document_by_id(db: Session, doc_id: int) -> Document | None:
    return db.scalar(select(Document).where(Document.id == doc_id))

def create_or_update_document(
    db: Session,
    *,
    title: str,
    category_id: int,
    description: str,
    content_text: str,
    file_path: str | None = None,
    doc: Document | None = None,
) -> Document:
    if doc is None:
        doc = Document(
            title=title,
            category_id=category_id,
            description=description,
            content_text=content_text,
            file_path=file_path,
            views=0,
            created_at=datetime.now(),
        )
        db.add(doc)
    else:
        doc.title = title
        doc.category_id = category_id
        doc.description = description
        doc.content_text = content_text
        if file_path:
            doc.file_path = file_path

    db.commit()
    db.refresh(doc)
    return doc

def delete_document(db: Session, doc: Document) -> None:
    db.delete(doc)
    db.commit()

# --- Категории документов ---
def create_doc_category(db: Session, name: str) -> DocumentCategory:
    cat = DocumentCategory(name=name)
    db.add(cat)
    db.commit()
    db.refresh(cat)
    return cat

def update_doc_category(db: Session, cat_id: int, name: str) -> None:
    cat = db.scalar(select(DocumentCategory).where(DocumentCategory.id == cat_id))
    if cat:
        cat.name = name
        db.commit()

def delete_doc_category(db: Session, cat_id: int) -> None:
    cat = db.scalar(select(DocumentCategory).where(DocumentCategory.id == cat_id))
    if cat:
        db.delete(cat)
        db.commit()

# --- Категории Wiki ---
def create_wiki_category(db: Session, name: str) -> WikiCategory:
    cat = WikiCategory(name=name)
    db.add(cat)
    db.commit()
    db.refresh(cat)
    return cat

def update_wiki_category(db: Session, cat_id: int, name: str) -> None:
    cat = db.scalar(select(WikiCategory).where(WikiCategory.id == cat_id))
    if cat:
        cat.name = name
        db.commit()

def delete_wiki_category(db: Session, cat_id: int) -> None:
    cat = db.scalar(select(WikiCategory).where(WikiCategory.id == cat_id))
    if cat:
        db.delete(cat)
        db.commit()
