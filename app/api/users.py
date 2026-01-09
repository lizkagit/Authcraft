from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List
from app.db.session import get_db
from app.models.user import User
from app.schemas.user import UserOut
from app.api.auth import get_current_user # Импортируем из auth

router = APIRouter(prefix="/users", tags=["Пользователи"])

# Та самая проверка на админа
def check_admin_access(current_user: User = Depends(get_current_user)):
    # Мы проверяем связь role, которую SQLAlchemy подтянет из базы
    if not current_user.role or current_user.role.name != "admin":
        from fastapi import HTTPException, status
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Доступ запрещен: требуются права администратора"
        )
    return current_user

@router.get("/", response_model=List[UserOut])
def get_all_users(
    db: Session = Depends(get_db),
    admin_user: User = Depends(check_admin_access) # Защита!
):
    """
    Список всех пользователей (Только для Админа)
    """
    return db.query(User).all()

@router.get("/me", response_model=UserOut)
def get_my_profile(current_user: User = Depends(get_current_user)):
    """
    Просмотр своего профиля (Доступно любому авторизованному юзеру)
    """
    return current_user
@router.delete("/me")
def delete_my_account(
    db: Session = Depends(get_db), 
    current_user: User = Depends(get_current_user)
):
    # Мягкое удаление
    current_user.is_active = False
    db.commit()
    return {"message": "Аккаунт деактивирован. Вы больше не сможете войти."}