from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base

if TYPE_CHECKING:
    from app.models.employee import Employee


class Favorite(Base):
    __tablename__ = "favorites"

    id: Mapped[int] = mapped_column(primary_key=True)
    employee_id: Mapped[int] = mapped_column(ForeignKey("employees.id"))
    target_type: Mapped[str] = mapped_column(String(50))  # "document" или "article"
    target_id: Mapped[int] = mapped_column()

    employee: Mapped["Employee"] = relationship(back_populates="favorites")
