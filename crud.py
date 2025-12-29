import random
from sqlalchemy.orm import Session
from models import User, Prize

def get_all_users(db: Session):
    """Получить всех пользователей"""
    return db.query(User).all()

def get_all_prizes(db: Session):
    """Получить все призы"""
    return db.query(Prize).all()

def get_user_by_id(db: Session, user_id: int):
    """Получить пользователя по ID"""
    return db.query(User).filter(User.id == user_id).first()

def get_prize_by_id(db: Session, prize_id: int):
    """Получить приз по ID"""
    return db.query(Prize).filter(Prize.id == prize_id).first()

def distribute_prizes(db: Session):
    """
    Распределить призы между пользователями случайным образом
    """
    # Получаем всех пользователей и призы
    users = get_all_users(db)
    prizes = get_all_prizes(db)
    
    if not users:
        return {"error": "Нет пользователей для распределения"}
    
    if not prizes:
        return {"error": "Нет призов для распределения"}
    
    # Подготавливаем список призов с учетом количества каждого приза
    prize_pool = []
    for prize in prizes:
        # Добавляем id приза столько раз, сколько указано в quantity
        prize_pool.extend([prize.id] * prize.quantity)
    
    # Перемешиваем список призов
    random.shuffle(prize_pool)
    
    # Перемешиваем пользователей
    random.shuffle(users)
    
    # Распределяем призы
    results = []
    for i, user in enumerate(users):
        if i < len(prize_pool):
            # Назначаем приз пользователю
            user.prize_id = prize_pool[i]
            prize = get_prize_by_id(db, prize_pool[i])
            results.append({
                "user_id": user.id,
                "user_name": user.name,
                "prize_id": prize_pool[i],
                "prize_name": prize.name if prize else None
            })
        else:
            # Если призов меньше, чем пользователей
            user.prize_id = None
            results.append({
                "user_id": user.id,
                "user_name": user.name,
                "prize_id": None,
                "prize_name": None
            })
    
    # Сохраняем изменения в базе данных
    db.commit()
    
    return {
        "message": "Призы успешно распределены",
        "total_users": len(users),
        "total_prizes": len(prize_pool),
        "distribution": results
    }

def reset_distribution(db: Session):
    """Сбросить все призы у пользователей"""
    users = get_all_users(db)
    for user in users:
        user.prize_id = None
    db.commit()
    return {"message": "Распределение призов сброшено"}

def add_user(db: Session, name: str, email: str):
    """Добавить нового пользователя"""
    user = User(name=name, email=email)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user

def add_prize(db: Session, name: str, description: str = None, quantity: int = 1):
    """Добавить новый приз"""
    prize = Prize(name=name, description=description, quantity=quantity)
    db.add(prize)
    db.commit()
    db.refresh(prize)
    return prize