    import random
from datetime import date, datetime, timedelta
from faker import Faker
from passlib.context import CryptContext
from sqlalchemy import select

from app.db import SessionLocal
from app.models import (
    Article,
    ArticleRevision,
    Department,
    Document,
    DocumentCategory,
    Employee,
    Vacation,
    WikiCategory,
)

fake = Faker("ru_RU")
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

DEPARTMENTS = [
    "Отдел экологического мониторинга",
    "Отдел обращения с отходами",
    "Лаборатория анализа проб",
    "Отдел проектной документации (ОВОС)",
    "Юридический и договорной отдел",
    "Административно-управленческий персонал",
]

POSITIONS = [
    "Инженер-эколог",
    "Ведущий специалист",
    "Химик-аналитик",
    "Эколог-аудитор",
    "Проектировщик ОВОС",
]

DOC_CATEGORIES = [
    "Приказы и распоряжения",
    "Регламенты и стандарты",
    "Охрана труда",
    "Шаблоны заявлений",
    "Экологическая отчётность",
]

WIKI_CATEGORIES = [
    "Адаптация новичков",
    "Полевые выезды и лаборатория",
    "Экологическое законодательство",
    "ИТ-сервисы и офис",
]


def seed():
    db = SessionLocal()

    if db.scalar(select(Employee).limit(1)):
        print("База уже заполнена.")
        db.close()
        return

    departments = []
    for name in DEPARTMENTS:
        dep = Department(name=name)
        db.add(dep)
        departments.append(dep)
    db.flush()

    employees = []
    today = date.today()
    common_hash = pwd_context.hash("123456")

    for i in range(60):
        dep = departments[i % len(departments)]
        is_admin = i < 2

        if i == 0:
            full_name = "Смирнов Алексей Викторович"
            email = "admin@ecoport.ru"
        elif i == 1:
            full_name = "Ковалёва Елена Сергеевна"
            email = "admin2@ecoport.ru"
        else:
            full_name = fake.name()
            email = f"user{i}@ecoport.ru"

        if i in (2, 3, 4):
            bday = today + timedelta(days=i)
            birth_date = bday.replace(year=1992)
        else:
            birth_date = fake.date_of_birth(minimum_age=23, maximum_age=55)

        emp = Employee(
            full_name=full_name,
            position=random.choice(POSITIONS),
            phone=fake.phone_number(),
            email=email,
            birth_date=birth_date,
            role="admin" if is_admin else "employee",
            password_hash=common_hash,
            department_id=dep.id,
        )
        db.add(emp)
        employees.append(emp)
    db.flush()

    db.add(Vacation(
        employee_id=employees[0].id,
        start_date=today - timedelta(days=1),
        end_date=today + timedelta(days=10),
        status="approved",
        comment="Ежегодный отпуск",
    ))
    db.add(Vacation(
        employee_id=employees[6].id,
        start_date=today,
        end_date=today + timedelta(days=7),
        status="approved",
        comment="Пересекающийся отпуск в том же отделе",
    ))

    for emp in employees[7:27]:
        start = today + timedelta(days=random.randint(-60, 120))
        end = start + timedelta(days=14)
        status = "approved" if start <= today else random.choice(["approved", "pending", "rejected"])
        db.add(Vacation(
            employee_id=emp.id,
            start_date=start,
            end_date=end,
            status=status,
            comment="Плановый отпуск по графику",
        ))

    doc_cats = []
    for name in DOC_CATEGORIES:
        cat = DocumentCategory(name=name)
        db.add(cat)
        doc_cats.append(cat)
    db.flush()

    doc_titles = [
        "Приказ № 14-ОД «О переходе на безбумажный ЭДО»",
        "Приказ № 29-ОД «О графике выездных проверок»",
        "Приказ № 41-ОД «О назначении ответственных за ПЭК»",
        "Регламент отбора проб атмосферного воздуха",
        "Стандарт оформления отчёта ОВОС",
        "Регламент обращения с отходами I–II классов",
        "Инструкция по охране труда на полигонах ТКО",
        "Инструкция по работе в химической лаборатории",
        "Памятка по пожарной безопасности в офисе",
        "Шаблон заявления на ежегодный отпуск",
        "Бланк авансового отчёта по командировке",
        "Чек-лист приёмки проектной документации",
        "Методичка по заполнению формы 2-ТП (отходы)",
        "Памятка по расчёту платы за НВОС",
        "График сдачи квартальной отчётности АО «Экология»",
    ]

    for i, title in enumerate(doc_titles):
        cat = doc_cats[i // 3]
        db.add(Document(
            title=title,
            category_id=cat.id,
            description=f"Внутренний документ компании АО «Экология»: {title}.",
            content_text=(
                f"{title}\n\n"
                "1. Общие положения.\n"
                "Документ обязателен для всех сотрудников профильных отделов АО «Экология».\n\n"
                "2. Порядок работы.\n"
                "Соблюдайте требования экологической безопасности и стандарты ISO 14001."
            ),
            file_path=None,
            views=random.randint(10, 100),
            created_at=datetime.now() - timedelta(days=i * 3),
        ))

    wiki_cats = []
    for name in WIKI_CATEGORIES:
        wcat = WikiCategory(name=name)
        db.add(wcat)
        wiki_cats.append(wcat)
    db.flush()

    wiki_topics = [
        "Гид первого дня для нового сотрудника",
        "Как оформить отпуск и найти замену",
        "Оформление командировок на объекты заказчиков",
        "Структура отделов АО «Экология»",
        "Словарь терминов: ПЭК, ОВОС, НВОС, СЗЗ",
        "Чек-лист оборудования перед выездом на замеры",
        "Правила маркировки и доставки проб в лабораторию",
        "График поверки средств измерений (СИ)",
        "Определение класса опасности отходов по ФККО",
        "Действия инженера при превышении ПДК",
        "Категории объектов НВОС (I–IV категории)",
        "Отчётность по экосбору и РОП",
        "Этапы прохождения экологической экспертизы (ГЭЭ)",
        "Порядок установления санитарно-защитных зон (СЗЗ)",
        "Календарь сдачи экологической отчётности",
        "Настройка корпоративного VPN и сетевых дисков",
        "Правила раздельного сбора и безбумажного офиса",
        "Бронирование переговорок и служебных машин",
        "Правила информационной безопасности",
        "Как пользоваться поиском и избранным в ЭкоПорте",
    ]

    for i, title in enumerate(wiki_topics):
        wcat = wiki_cats[i // 5]
        body = (
            f"# {title}\n\n"
            f"Практическая инструкция для сотрудников **АО «Экология»**.\n\n"
            "## Основные шаги\n"
            "1. Ознакомьтесь с актуальными регламентами в разделе **Документы**.\n"
            "2. При возникновении вопросов обратитесь к руководителю своего отдела.\n"
            "3. Добавьте эту статью в **Избранное**, чтобы получать уведомления об обновлениях."
        )
        article = Article(
            title=title,
            category_id=wcat.id,
            body_md=body,
            updated_at=datetime.now() - timedelta(days=i),
            author_id=employees[0].id,
        )
        db.add(article)
        db.flush()

        db.add(ArticleRevision(
            article_id=article.id,
            body_md=body,
            author_id=employees[0].id,
            created_at=article.updated_at,
        ))

    db.commit()
    db.close()

    print("Готово! База заполнена.")
    print("Админ 1: admin@ecoport.ru / 123456")
    print("Админ 2: admin2@ecoport.ru / 123456")
    print("Обычный сотрудник: user2@ecoport.ru / 123456")


if __name__ == "__main__":
    seed()
