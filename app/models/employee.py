import enum
from datetime import date
from typing import TYPE_CHECKING

from sqlalchemy import Date, Enum, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base

if TYPE_CHECKING:
    from app.models.department import Department
    from app.models.vacation import Vacation
    from app.models.wiki import Article
    from app.models.favorite import Favorite
    from app.models.notification import Notification


class Role(str, enum.Enum):
    employee = "employee"
    admin = "admin"


class Employee(Base):
    __tablename__ = "employees"

    id: Mapped[int] = mapped_column(primary_key=True)
    full_name: Mapped[str] = mapped_column(String(200))
    position: Mapped[str | None] = mapped_column(String(200))
    phone: Mapped[str | None] = mapped_column(String(50))
    email: Mapped[str] = mapped_column(String(200), unique=True)
    birth_date: Mapped[date | None] = mapped_column(Date)
    role: Mapped[Role] = mapped_column(
        Enum(Role, native_enum=False), default=Role.employee
    )
    password_hash: Mapped[str] = mapped_column(String(200))
    department_id: Mapped[int | None] = mapped_column(ForeignKey("departments.id"))

    department: Mapped["Department | None"] = relationship(back_populates="employees")
    vacations: Mapped[list["Vacation"]] = relationship(back_populates="employee")
    articles: Mapped[list["Article"]] = relationship(back_populates="author")
    favorites: Mapped[list["Favorite"]] = relationship(back_populates="employee")
    notifications: Mapped[list["Notification"]] = relationship(back_populates="employee")
