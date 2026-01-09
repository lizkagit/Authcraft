from app.db.session import SessionLocal
from app.models.user import User
from app.models.rbac import Role, BusinessElement, AccessRule
from app.core.security import get_password_hash
from app.db.session import engine, Base
Base.metadata.create_all(bind=engine)
def seed_everything():
    db = SessionLocal()
    try:
        # Проверяем, есть ли уже роли
        admin_role = db.query(Role).filter(Role.name == "admin").first()
        if not admin_role:
            admin_role = Role(name="admin", description="Full Access")
            user_role = Role(name="user", description="Read Only")
            db.add_all([admin_role, user_role])
            db.commit()
            print("Роли созданы!")
        else:
            print("Роли уже существуют, пропускаем...")

        # Проверяем, есть ли уже админ
        admin_user = db.query(User).filter(User.email == "admin@test.com").first()
        if not admin_user:
            #  логика создания пользователя
            new_admin = User(
                email="admin@test.com",
                hashed_password=get_password_hash("admin123"),
                role_id=admin_role.id,
                is_active=True
            )
            db.add(new_admin)
            db.commit()
            print("Админ создан!")
        else:
            print("Админ уже есть, пропускаем...")

    except Exception as e:
        db.rollback()
        print(f"Ошибка при сидировании: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    seed_everything()