from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.api.auth import get_current_user
from app.models.user import User
from app.models.rbac import BusinessElement, AccessRule, Role

router = APIRouter(prefix="/business", tags=["Бизнес-логика и Права"])

#Работа с бизнес-объектами на основе прав в БД -

@router.get("/items")
def get_items(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
   
    # Ищем все правила для роли текущего юзера, где разрешено чтение
    allowed_rules = db.query(AccessRule).filter(
        AccessRule.role_id == current_user.role_id,
        AccessRule.read_permission == True
    ).all()
    
    element_ids = [r.element_id for r in allowed_rules]
    
    # Возвращаем сами элементы из базы
    elements = db.query(BusinessElement).filter(BusinessElement.id.in_(element_ids)).all()
    return elements

@router.post("/items/{element_id}/action")
def perform_action(
    element_id: int, 
    db: Session = Depends(get_db), 
    current_user: User = Depends(get_current_user)
):
    #  Ищем правило именно для РОЛИ текущего пользователя и этого ЭЛЕМЕНТА
    rule = db.query(AccessRule).filter(
        AccessRule.role_id == current_user.role_id,
        AccessRule.element_id == element_id
    ).first()

    # 2Проверяем, нашли ли мы правило и разрешено ли создание
    if not rule or not rule.create_permission:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Доступ запрещен. Роль: {current_user.role_id}, Элемент: {element_id}"
        )
    
    return {"message": "Успешно! У вас (Админа) есть доступ."}

# Управление правами (Только для Админа по ТЗ) 

@router.get("/rules")
def get_all_rules(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    if current_user.role.name != "admin":
        raise HTTPException(status_code=403, detail="Только админ видит таблицу прав")
    return db.query(AccessRule).all()

@router.patch("/rules/{rule_id}")
def update_rule(
    rule_id: int, 
    read: bool = None, 
    create: bool = None, 
    update: bool = None, 
    delete: bool = None,
    db: Session = Depends(get_db), 
    current_user: User = Depends(get_current_user)
):
    if current_user.role.name != "admin":
        raise HTTPException(status_code=403, detail="Только админ может менять права")
    
    rule = db.query(AccessRule).filter(AccessRule.id == rule_id).first()
    if not rule:
        raise HTTPException(status_code=404, detail="Правило не найдено")
    
    # Если передали значение в Swagger, оно обновится в базе
    if read is not None: rule.read_permission = read
    if create is not None: rule.create_permission = create
    if update is not None: rule.update_permission = update
    if delete is not None: rule.delete_permission = delete
    
    db.commit()
    db.refresh(rule)
    return {"status": "updated", "rule": rule}