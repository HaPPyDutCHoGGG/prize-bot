from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
import models
import crud
from database import engine, get_db
from pydantic import BaseModel
import uvicorn
from fastapi.middleware.cors import CORSMiddleware

# Создаем таблицы в базе данных
models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Prize Distribution API",
    version="1.0.0",
    description="API для распределения призов между пользователями"
)

# Настройка CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Модели Pydantic
class UserBase(BaseModel):
    name: str
    email: str

class UserCreate(UserBase):
    pass

class UserResponse(UserBase):
    id: int
    prize_id: int | None = None
    
    class Config:
        from_attributes = True

class UserWithPrizeResponse(UserResponse):
    prize_name: str | None = None
    prize_description: str | None = None

class PrizeBase(BaseModel):
    name: str
    description: str | None = None
    quantity: int = 1

class PrizeCreate(PrizeBase):
    pass

class PrizeResponse(PrizeBase):
    id: int
    
    class Config:
        from_attributes = True

# Новые эндпоинты для удобства бота
@app.get("/api/health")
def health_check():
    """Проверка здоровья API"""
    return {"status": "healthy", "service": "prize-distribution-api"}

@app.get("/api/users/email/{email}")
def get_user_by_email(email: str, db: Session = Depends(get_db)):
    """Получить пользователя по email (для бота)"""
    # Ищем пользователя по email
    from sqlalchemy import or_
    user = db.query(models.User).filter(models.User.email.ilike(f"%{email}%")).first()
    
    if not user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")
    
    # Получаем информацию о призе, если есть
    prize_info = None
    if user.prize_id:
        prize = db.query(models.Prize).filter(models.Prize.id == user.prize_id).first()
        if prize:
            prize_info = {
                "prize_name": prize.name,
                "prize_description": prize.description
            }
    
    return {
        "id": user.id,
        "name": user.name,
        "email": user.email,
        "prize_id": user.prize_id,
        **prize_info
    }

@app.get("/api/users/search/")
def search_users(query: str = "", db: Session = Depends(get_db)):
    """Поиск пользователей по имени или email"""
    from sqlalchemy import or_
    
    users = db.query(models.User).filter(
        or_(
            models.User.name.ilike(f"%{query}%"),
            models.User.email.ilike(f"%{query}%")
        )
    ).limit(20).all()
    
    return users

# Существующие эндпоинты (оставляем без изменений)
@app.get("/")
def read_root():
    return {"message": "API для распределения призов между пользователями"}

@app.get("/users/", response_model=List[UserResponse])
def get_users(db: Session = Depends(get_db)):
    """Получить всех пользователей"""
    users = crud.get_all_users(db)
    return users

@app.get("/users/{user_id}", response_model=UserResponse)
def get_user(user_id: int, db: Session = Depends(get_db)):
    """Получить пользователя по ID"""
    user = crud.get_user_by_id(db, user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="Пользователь не найден")
    return user

@app.post("/users/", response_model=UserResponse)
def create_user(user: UserCreate, db: Session = Depends(get_db)):
    """Создать нового пользователя"""
    return crud.add_user(db, user.name, user.email)

@app.get("/prizes/", response_model=List[PrizeResponse])
def get_prizes(db: Session = Depends(get_db)):
    """Получить все призы"""
    prizes = crud.get_all_prizes(db)
    return prizes

@app.get("/prizes/{prize_id}", response_model=PrizeResponse)
def get_prize(prize_id: int, db: Session = Depends(get_db)):
    """Получить приз по ID"""
    prize = crud.get_prize_by_id(db, prize_id)
    if prize is None:
        raise HTTPException(status_code=404, detail="Приз не найден")
    return prize

@app.post("/prizes/", response_model=PrizeResponse)
def create_prize(prize: PrizeCreate, db: Session = Depends(get_db)):
    """Создать новый приз"""
    return crud.add_prize(db, prize.name, prize.description, prize.quantity)

@app.post("/distribute/")
def distribute_prizes(db: Session = Depends(get_db)):
    """Распределить призы между пользователями случайным образом"""
    return crud.distribute_prizes(db)

@app.post("/reset/")
def reset_prizes(db: Session = Depends(get_db)):
    """Сбросить все назначенные призы"""
    return crud.reset_distribution(db)

@app.get("/stats/")
def get_statistics(db: Session = Depends(get_db)):
    """Получить статистику распределения"""
    from sqlalchemy import func
    
    users = crud.get_all_users(db)
    prizes = crud.get_all_prizes(db)
    
    total_users = len(users)
    users_with_prizes = sum(1 for user in users if user.prize_id is not None)
    users_without_prizes = total_users - users_with_prizes
    
    total_prizes_available = sum(prize.quantity for prize in prizes)
    
    prize_distribution = {}
    for prize in prizes:
        count = sum(1 for user in users if user.prize_id == prize.id)
        prize_distribution[prize.name] = {
            "assigned": count,
            "available": prize.quantity,
            "remaining": prize.quantity - count
        }
    
    return {
        "total_users": total_users,
        "users_with_prizes": users_with_prizes,
        "users_without_prizes": users_without_prizes,
        "total_prizes_available": total_prizes_available,
        "prize_distribution": prize_distribution
    }

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)