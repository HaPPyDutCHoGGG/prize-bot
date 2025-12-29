import os
import logging
from typing import Dict, List
from dotenv import load_dotenv
import httpx
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ContextTypes,
    filters
)

# Загружаем переменные окружения
load_dotenv()

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Конфигурация
API_URL = os.getenv("API_URL", "http://localhost:8000")
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
ADMIN_CHAT_ID = os.getenv("ADMIN_CHAT_ID")

# Глобальные переменные для хранения состояния пользователей
user_states: Dict[int, Dict] = {}

class APIClient:
    """Клиент для работы с API"""
    
    def __init__(self, base_url: str):
        self.base_url = base_url
        self.client = httpx.AsyncClient(timeout=30.0)
    
    async def add_user(self, name: str, email: str) -> Dict:
        """Добавить пользователя через API"""
        try:
            response = await self.client.post(
                f"{self.base_url}/users/",
                json={"name": name, "email": email}
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            logger.error(f"Ошибка при добавлении пользователя: {e}")
            raise
    
    async def distribute_prizes(self) -> Dict:
        """Распределить призы через API"""
        try:
            response = await self.client.post(f"{self.base_url}/distribute/")
            response.raise_for_status()
            return response.json()
        except Exception as e:
            logger.error(f"Ошибка при распределении призов: {e}")
            raise
    
    async def get_stats(self) -> Dict:
        """Получить статистику через API"""
        try:
            response = await self.client.get(f"{self.base_url}/stats/")
            response.raise_for_status()
            return response.json()
        except Exception as e:
            logger.error(f"Ошибка при получении статистики: {e}")
            raise
    
    async def get_user_by_email(self, email: str) -> Dict:
        """Найти пользователя по email"""
        try:
            response = await self.client.get(f"{self.base_url}/users/")
            response.raise_for_status()
            users = response.json()
            
            for user in users:
                if user["email"].lower() == email.lower():
                    return user
            return None
        except Exception as e:
            logger.error(f"Ошибка при поиске пользователя: {e}")
            raise
    
    async def get_all_users(self) -> List[Dict]:
        """Получить всех пользователей"""
        try:
            response = await self.client.get(f"{self.base_url}/users/")
            response.raise_for_status()
            return response.json()
        except Exception as e:
            logger.error(f"Ошибка при получении пользователей: {e}")
            raise
    
    async def get_all_prizes(self) -> List[Dict]:
        """Получить все призы"""
        try:
            response = await self.client.get(f"{self.base_url}/prizes/")
            response.raise_for_status()
            return response.json()
        except Exception as e:
            logger.error(f"Ошибка при получении призов: {e}")
            raise

# Создаем клиент API
api_client = APIClient(API_URL)

# Команды бота
async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /start"""
    user = update.effective_user
    welcome_text = f"""
👋 Привет, {user.first_name}!

Я бот для управления розыгрышем призов!

📋 Доступные команды:
/start - Начальное меню
/add_user - Добавить участника розыгрыша
/my_result - Узнать свой приз (по email)
/distribute - 🎲 Запустить розыгрыш (только для админов)
/stats - 📊 Статистика розыгрыша
/help - Справка по командам

Добавьте участников, затем запустите розыгрыш! 🎁
    """
    
    keyboard = [
        [InlineKeyboardButton("➕ Добавить участника", callback_data="add_user")],
        [InlineKeyboardButton("🎲 Запустить розыгрыш", callback_data="distribute")],
        [InlineKeyboardButton("📊 Статистика", callback_data="stats")],
        [InlineKeyboardButton("❓ Помощь", callback_data="help")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(welcome_text, reply_markup=reply_markup)

async def add_user_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /add_user"""
    user_id = update.effective_user.id
    user_states[user_id] = {"state": "awaiting_name"}
    
    await update.message.reply_text(
        "Введите имя и фамилию нового участника (например: Иван Иванов):"
    )

async def my_result_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /my_result"""
    user_id = update.effective_user.id
    user_states[user_id] = {"state": "awaiting_email_for_result"}
    
    await update.message.reply_text(
        "Введите ваш email, чтобы узнать результат розыгрыша:"
    )

async def distribute_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /distribute"""
    # Проверяем, является ли пользователь админом
    user_id = update.effective_user.id
    
    '''if str(user_id) != ADMIN_CHAT_ID:
        await update.message.reply_text("❌ Эта команда доступна только администраторам!")
        return'''
    #await update.message.reply_text("❌ Эта команда доступна только администраторам!")
    #return
    await update.message.reply_text("🔄 Запускаю розыгрыш призов...")
    
    try:
        # Запускаем распределение
        result = await api_client.distribute_prizes()
        
        # Формируем красивый ответ
        response_text = "🎉 Розыгрыш завершен!\n\n"
        response_text += f"📊 Статистика:\n"
        response_text += f"• Всего участников: {result.get('total_users', 0)}\n"
        response_text += f"• Всего призов: {result.get('total_prizes', 0)}\n\n"
        
        # Добавляем результаты распределения
        if "distribution" in result:
            response_text += "🏆 Результаты:\n"
            for user_data in result["distribution"]:
                if user_data.get("prize_name"):
                    response_text += f"• {user_data['user_name']} → {user_data['prize_name']}\n"
                else:
                    response_text += f"• {user_data['user_name']} → без приза\n"
        
        await update.message.reply_text(response_text)
        
    except Exception as e:
        await update.message.reply_text(f"❌ Ошибка при розыгрыше: {str(e)}")

async def stats_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /stats"""
    try:
        stats = await api_client.get_stats()
        
        response_text = "📊 Статистика розыгрыша:\n\n"
        response_text += f"👥 Всего участников: {stats.get('total_users', 0)}\n"
        response_text += f"🎁 С призами: {stats.get('users_with_prizes', 0)}\n"
        response_text += f"😔 Без призов: {stats.get('users_without_prizes', 0)}\n"
        response_text += f"📦 Всего призов доступно: {stats.get('total_prizes_available', 0)}\n\n"
        
        # Информация по призам
        if "prize_distribution" in stats:
            response_text += "🎁 Распределение призов:\n"
            for prize_name, prize_stats in stats["prize_distribution"].items():
                response_text += f"• {prize_name}: {prize_stats.get('assigned', 0)}/{prize_stats.get('available', 0)}\n"
        
        await update.message.reply_text(response_text)
        
    except Exception as e:
        await update.message.reply_text(f"❌ Ошибка при получении статистики: {str(e)}")

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /help"""
    help_text = """
📋 Справка по командам:

/start - Начальное меню
/add_user - Добавить нового участника розыгрыша
/my_result - Узнать свой приз (по email)
/distribute - 🎲 Запустить розыгрыш призов (только для админов)
/stats - 📊 Показать статистику розыгрыша
/help - Эта справка

📝 Процесс работы:
1. Добавьте участников с помощью /add_user
2. Запустите розыгрыш командой /distribute
3. Участники могут узнать свой приз командой /my_result

🎁 Удачи в розыгрыше!
    """
    await update.message.reply_text(help_text)

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик текстовых сообщений"""
    user_id = update.effective_user.id
    text = update.message.text
    
    # Проверяем состояние пользователя
    if user_id in user_states:
        state = user_states[user_id].get("state")
        
        if state == "awaiting_name":
            # Сохраняем имя и запрашиваем email
            user_states[user_id]["name"] = text
            user_states[user_id]["state"] = "awaiting_email"
            
            await update.message.reply_text(
                f"Отлично! Имя: {text}\nТеперь введите email участника:"
            )
            
        elif state == "awaiting_email":
            # Получаем сохраненное имя
            name = user_states[user_id].get("name", "")
            email = text
            
            try:
                # Добавляем пользователя через API
                await update.message.reply_text(f"🔄 Добавляю участника: {name} ({email})...")
                
                result = await api_client.add_user(name, email)
                
                # Очищаем состояние
                del user_states[user_id]
                
                await update.message.reply_text(
                    f"✅ Участник успешно добавлен!\n"
                    f"ID: {result.get('id', 'N/A')}\n"
                    f"Имя: {result.get('name', 'N/A')}\n"
                    f"Email: {result.get('email', 'N/A')}"
                )
                
            except Exception as e:
                await update.message.reply_text(f"❌ Ошибка при добавлении участника: {str(e)}")
                del user_states[user_id]
                
        elif state == "awaiting_email_for_result":
            email = text
            
            try:
                await update.message.reply_text(f"🔍 Ищу результаты для {email}...")
                
                # Получаем всех пользователей и ищем по email
                users = await api_client.get_all_users()
                target_user = None
                
                for user in users:
                    if user.get("email", "").lower() == email.lower():
                        target_user = user
                        break
                
                if not target_user:
                    await update.message.reply_text(f"❌ Участник с email {email} не найден!")
                    del user_states[user_id]
                    return
                
                # Получаем призы
                prizes = await api_client.get_all_prizes()
                prize_map = {prize["id"]: prize for prize in prizes}
                
                # Формируем ответ
                if target_user.get("prize_id"):
                    prize = prize_map.get(target_user["prize_id"])
                    if prize:
                        await update.message.reply_text(
                            f"🎉 Поздравляем!\n\n"
                            f"Участник: {target_user.get('name', 'N/A')}\n"
                            f"Email: {target_user.get('email', 'N/A')}\n"
                            f"🏆 Ваш приз: {prize.get('name', 'N/A')}\n"
                            f"📝 Описание: {prize.get('description', 'Нет описания')}"
                        )
                    else:
                        await update.message.reply_text(
                            f"ℹ️ Участник найден, но информация о призе недоступна."
                        )
                else:
                    await update.message.reply_text(
                        f"😔 Пока без приза\n\n"
                        f"Участник: {target_user.get('name', 'N/A')}\n"
                        f"Email: {target_user.get('email', 'N/A')}\n"
                        f"Статус: Приз еще не распределен или призов не хватило"
                    )
                
                # Очищаем состояние
                del user_states[user_id]
                
            except Exception as e:
                await update.message.reply_text(f"❌ Ошибка при поиске результатов: {str(e)}")
                del user_states[user_id]
    
    else:
        # Если нет состояния, предлагаем начать
        await update.message.reply_text(
            "Не понимаю команду. Используйте /start для начала работы."
        )

async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик нажатий на кнопки"""
    query = update.callback_query
    await query.answer()
    
    if query.data == "add_user":
        await add_user_command(update, context)
    elif query.data == "distribute":
        await distribute_command(update, context)
    elif query.data == "stats":
        await stats_command(update, context)
    elif query.data == "help":
        await help_command(update, context)

async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик ошибок"""
    logger.error(f"Ошибка при обработке обновления: {context.error}")
    
    if update and update.effective_message:
        await update.effective_message.reply_text(
            "❌ Произошла ошибка. Пожалуйста, попробуйте еще раз."
        )

def main():
    """Запуск телеграм-бота"""
    if not TELEGRAM_BOT_TOKEN:
        print("❌ Ошибка: TELEGRAM_BOT_TOKEN не установлен в .env файле!")
        print("Получите токен у @BotFather в Telegram")
        return
    
    # Создаем приложение
    application = Application.builder().token(TELEGRAM_BOT_TOKEN).build()
    
    # Регистрируем обработчики команд
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("add_user", add_user_command))
    application.add_handler(CommandHandler("my_result", my_result_command))
    application.add_handler(CommandHandler("distribute", distribute_command))
    application.add_handler(CommandHandler("stats", stats_command))
    application.add_handler(CommandHandler("help", help_command))
    
    # Регистрируем обработчики сообщений и кнопок
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    application.add_handler(CallbackQueryHandler(button_callback))
    
    # Регистрируем обработчик ошибок
    application.add_error_handler(error_handler)
    
    # Запускаем бота
    print("🤖 Запуск телеграм-бота...")
    print(f"🌐 API URL: {API_URL}")
    
    if ADMIN_CHAT_ID:
        print(f"👑 Админский chat_id: {ADMIN_CHAT_ID}")
    else:
        print("⚠️  ADMIN_CHAT_ID не установлен. Команда /distribute будет доступна всем!")
    
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == '__main__':
    main()