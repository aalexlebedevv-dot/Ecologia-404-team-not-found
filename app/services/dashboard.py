from datetime import date, timedelta

from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from app.models import Article, Document, Employee, Vacation

def get_dashboard_data(db: Session) -> dict:
    today = date.today()

    # 1. Дни рождения на этой неделе (сегодня + 6 дней вперёд)
    week_month_days = {
        ((today + timedelta(days=i)).month, (today + timedelta(days=i)).day)
        for i in range(7)
    }
    all_employees = list(
        db.scalars(
            select(Employee)
            .options(joinedload(Employee.department))
            .where(Employee.birth_date.is_not(None))
        ).all()
    )
    birthdays_this_week = [
        emp for emp in all_employees
        if (emp.birth_date.month, emp.birth_date.day) in week_month_days
    ]

    # 2. Сейчас в отпуске (одобренные отпуска, захватывающие сегодняшнюю дату)
    vacations_stmt = (
        select(Vacation)
        .options(joinedload(Vacation.employee).joinedload(Employee.department))
        .where(
            Vacation.status == "approved",
            Vacation.start_date <= today,
            Vacation.end_date >= today,
        )
        .order_by(Vacation.end_date)
    )
    active_vacations = list(db.scalars(vacations_stmt).all())

    # 3. Последние 5 обновлённых статей Wiki
    articles_stmt = (
        select(Article)
        .options(joinedload(Article.category))
        .order_by(Article.updated_at.desc())
        .limit(5)
    )
    recent_articles = list(db.scalars(articles_stmt).all())

    # 4. Эко-счётчик (сумма просмотров документов * 3 листа бумаги)
    total_views = db.scalar(select(func.coalesce(func.sum(Document.views), 0))) or 0
    saved_sheets = total_views * 3

    return {
        "birthdays": birthdays_this_week,
        "active_vacations": active_vacations,
        "recent_articles": recent_articles,
        "total_views": total_views,
        "saved_sheets": saved_sheets,
    }
