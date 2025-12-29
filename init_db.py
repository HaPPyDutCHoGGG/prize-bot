import psycopg2
from dotenv import load_dotenv
import os

load_dotenv()

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("DB_NAME", "prize_db")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")

def init_database():
    """Создание базы данных и таблиц"""
    
    # Сначала подключаемся к postgres для создания базы данных
    conn = psycopg2.connect(
        host=DB_HOST,
        port=DB_PORT,
        user=DB_USER,
        password=DB_PASSWORD,
        database="postgres"
    )
    conn.autocommit = True
    cursor = conn.cursor()
    
    # Создаем базу данных если она не существует
    cursor.execute(f"SELECT 1 FROM pg_database WHERE datname = '{DB_NAME}'")
    exists = cursor.fetchone()
    if not exists:
        cursor.execute(f"CREATE DATABASE {DB_NAME}")
        print(f"База данных {DB_NAME} создана")
    
    cursor.close()
    conn.close()
    
    # Теперь подключаемся к созданной базе данных
    conn = psycopg2.connect(
        host=DB_HOST,
        port=DB_PORT,
        user=DB_USER,
        password=DB_PASSWORD,
        database=DB_NAME
    )
    conn.autocommit = True
    cursor = conn.cursor()
    
    # Создаем таблицу пользователей
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id SERIAL PRIMARY KEY,
        name VARCHAR(100) NOT NULL,
        email VARCHAR(100) UNIQUE NOT NULL,
        prize_id INTEGER
    )
    """)
    
    # Создаем таблицу призов
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS prizes (
        id SERIAL PRIMARY KEY,
        name VARCHAR(100) NOT NULL,
        quantity INTEGER DEFAULT 1
    )
    """)
    
    # Добавляем внешний ключ
    cursor.execute("""
    ALTER TABLE users 
    ADD CONSTRAINT fk_prize 
    FOREIGN KEY (prize_id) 
    REFERENCES prizes(id)
    ON DELETE SET NULL
    """)
    
    # Добавляем тестовые данные
    cursor.execute("""
    INSERT INTO users (name, email) VALUES
    ('Ivan Ivanov', 'ivan@example.com'),
    ('Maria Petrova', 'maria@example.com'),
    ('Alex Sidorov', 'alexey@example.com'),
    ('Elena Kznetsova', 'elena@example.com'),
    ('Dmiriy Smirnov', 'dmitry@example.com')
    ON CONFLICT (email) DO NOTHING
    """)
    
    cursor.execute("""
    INSERT INTO prizes (name, quantity) VALUES
    ('iPhone 15', 1),
    ('Dell laptop', 1),
    ('Sony headphones', 2),
    ('Apple watch', 3),
    ('Gift card', 2)
    ON CONFLICT DO NOTHING
    """)
    
    print("Таблицы созданы и тестовые данные добавлены")
    
    cursor.close()
    conn.close()

if __name__ == "__main__":
    init_database()