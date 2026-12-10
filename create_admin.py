from app.db import SessionLocal
from app.models.employee import Employee, Role
from app.services.security import hash_password

db = SessionLocal()
if not db.query(Employee).filter(Employee.email == "admin@eco.ru").first():
    db.add(Employee(
        full_name="Админ Админович",
        email="admin@eco.ru",
        role=Role.admin,
        password_hash=hash_password("admin123"),
    ))
    db.commit()
    print("Админ создан")
else:
    print("Админ уже есть")
db.close()
