"""Add PostgreSQL full-text search GIN indexes

Revision ID: add_fts_gin_indexes
Revises: 
Create Date: 2026-12-10
"""
from alembic import op

# Внимание: когда заберёшь код напарника, впиши в down_revision
# ID его последней миграции из папки alembic/versions/
revision = "add_fts_gin_indexes"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Индекс полнотекстового поиска по сотрудникам (ФИО, должность, email)
    op.execute(
        """
        CREATE INDEX IF NOT EXISTS ix_employees_fts
        ON employees
        USING GIN (
            to_tsvector(
                'russian',
                coalesce(full_name, '') || ' ' ||
                coalesce(position, '') || ' ' ||
                coalesce(email, '')
            )
        );
        """
    )

    # Индекс полнотекстового поиска по документам (название, описание, текст)
    op.execute(
        """
        CREATE INDEX IF NOT EXISTS ix_documents_fts
        ON documents
        USING GIN (
            to_tsvector(
                'russian',
                coalesce(title, '') || ' ' ||
                coalesce(description, '') || ' ' ||
                coalesce(content_text, '')
            )
        );
        """
    )

    # Индекс полнотекстового поиска по статьям Wiki (заголовок и Markdown-текст)
    op.execute(
        """
        CREATE INDEX IF NOT EXISTS ix_articles_fts
        ON articles
        USING GIN (
            to_tsvector(
                'russian',
                coalesce(title, '') || ' ' ||
                coalesce(body_md, '')
            )
        );
        """
    )


def downgrade() -> None:
    op.execute("DROP INDEX IF EXISTS ix_articles_fts;")
    op.execute("DROP INDEX IF EXISTS ix_documents_fts;")
    op.execute("DROP INDEX IF EXISTS ix_employees_fts;")
