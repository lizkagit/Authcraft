from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.user import User
from app.models.rbac import Role # Добавили импорт моделей ролей
from app.schemas.user import UserCreate, UserOut
from app.core.security import get_password_hash
from datetime import datetime, timedelta
from fastapi.security import OAuth2PasswordRequestForm
  
router = APIRouter(prefix="/auth", tags=["Аутентификация"])

@router.post("/register", response_model=UserOut)
def register(user_in: UserCreate, db: Session = Depends(get_db)):
    #  Сверка паролей
    if user_in.password != user_in.password_repeat:
        raise HTTPException(status_code=400, detail="Пароли не совпадают")

    # Проверка email
    if db.query(User).filter(User.email == user_in.email).first():
        raise HTTPException(status_code=400, detail="Email уже занят")

    #  Инициализация ролей (если их нет)
    admin_role = db.query(Role).filter(Role.name == "admin").first()
    if not admin_role:
        admin_role = Role(name="admin", description="Admin")
        db.add(admin_role)
        db.add(Role(name="user", description="User"))
        db.commit()
        db.refresh(admin_role)

    # Проверка на первого пользователя
    is_first = db.query(User).count() == 0
    
    #  СОЗДАНИЕ ЮЗЕРА 
    new_user = User(
        email=user_in.email,
        hashed_password=get_password_hash(user_in.password),
        first_name=user_in.first_name,  
        last_name=user_in.last_name,    
        is_active=True,
        role_id=admin_role.id if is_first else 2 # 2 обычно id роли 'user'
    )
    
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from app.core.config import settings 

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")

def get_current_user(db: Session = Depends(get_db), token: str = Depends(oauth2_scheme)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Не удалось подтвердить личность",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        # Декодируем токен
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        email: str = payload.get("sub")
        if email is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
        
    user = db.query(User).filter(User.email == email).first()
    if user is None:
        raise credentials_exception
    return user

# Вспомогательная функция для создания токена
def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt

@router.post("/login")
def login(
    db: Session = Depends(get_db), 
    form_data: OAuth2PasswordRequestForm = Depends()
):
    # Ищем пользователя по email (в OAuth2PasswordRequestForm поле username используется для email)
    user = db.query(User).filter(User.email == form_data.username).first()
    
    # Проверяем существование и пароль
    from app.core.security import verify_password
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=401,
            detail="Неверный email или пароль",
            headers={"WWW-Authenticate": "Bearer"},
        )
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Ваш аккаунт деактивирован"
        )

    #  Генерируем токен
    access_token = create_access_token(data={"sub": user.email})
    
    return {
        "access_token": access_token, 
        "token_type": "bearer"
    }
@router.post("/logout")
def logout():
    return {"message": "Вы успешно вышли. Удалите токен на стороне клиента."}