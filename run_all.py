import subprocess
import threading
import time
import os
from dotenv import load_dotenv

load_dotenv()

def run_fastapi():
    """Запуск FastAPI приложения"""
    print("🚀 Запуск FastAPI приложения...")
    subprocess.run(["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"])

def run_telegram_bot():
    """Запуск телеграм-бота"""
    print("🤖 Запуск телеграм-бота...")
    time.sleep(3)  # Даем FastAPI время на запуск
    subprocess.run(["python", "telegram_bot.py"])

if __name__ == "__main__":
    print("=" * 50)
    print("🎁 Запуск системы распределения призов")
    print("=" * 50)
    
    # Проверяем наличие токена бота
    if not os.getenv("TELEGRAM_BOT_TOKEN"):
        print("\n⚠️  Внимание: TELEGRAM_BOT_TOKEN не установлен!")
        print("Чтобы получить токен:")
        print("1. Откройте Telegram и найдите @BotFather")
        print("2. Создайте нового бота с помощью команды /newbot")
        print("3. Скопируйте токен и добавьте его в файл .env")
        print("Пример: TELEGRAM_BOT_TOKEN=1234567890:ABCdefGHIjklMNOpqrsTUVwxyz")
        
        # Создаем пример .env файла если его нет
        if not os.path.exists(".env"):
            with open(".env.example", "w") as f:
                f.write("""#    Настройки базы данных
                                DB_HOST=localhost
                                DB_PORT=5432
                                DB_NAME=prize_db
                                DB_USER=postgres
                                DB_PASSWORD=yourpassword

                                # Настройки API
                                API_URL=http://localhost:8000

                                # Настройки телеграм-бота
                                TELEGRAM_BOT_TOKEN=your_telegram_bot_token_here
                                ADMIN_CHAT_ID=your_chat_id_here
                                """)
            print("\n📄 Создан файл .env.example. Скопируйте его в .env и заполните настройки")
        
        run_fastapi = input("\nЗапустить только FastAPI (без бота)? (y/n): ").lower() == 'y'
        
        if run_fastapi:
            run_fastapi()
        else:
            print("❌ Запуск отменен. Настройте .env файл и попробуйте снова.")
    else:
        # Запускаем оба сервиса в отдельных потоках
        api_thread = threading.Thread(target=run_fastapi, daemon=True)
        bot_thread = threading.Thread(target=run_telegram_bot, daemon=True)
        
        api_thread.start()
        bot_thread.start()
        
        # Ждем завершения потоков
        api_thread.join()
        bot_thread.join()