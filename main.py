"""
Главный модуль Telegram-бота знакомств Svaiper.
MVP (Minimum Viable Product) с функциями:
- Регистрация пользователя
- Просмотр и свайпинг анкет
- Матчи (взаимные лайки)
- Чаты между матчами
- Редактирование профиля
"""
import logging
from aiogram import Bot, Dispatcher, F
from aiogram.types import BotCommand
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.exceptions import TelegramNetworkError
from aiogram.client.session.aiohttp import AiohttpSession
import asyncio
import aiohttp
from aiohttp_socks import ProxyConnector

from config import config
from database import db

# Import handlers
from handlers_start import router as start_router
from handlers_registration import router as registration_router
from handlers_swipe import router as swipe_router
from handlers_profile import router as profile_router
from handlers_matches import router as matches_router

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


async def set_bot_commands(bot: Bot) -> None:
    """Установить команды бота."""
    commands = [
        BotCommand(command="start", description="Начать работу с ботом"),
        BotCommand(command="help", description="Помощь"),
        BotCommand(command="profile", description="Мой профиль"),
    ]
    await bot.set_my_commands(commands)


async def main() -> None:
    """Основная функция запуска бота."""
    bot = None
    try:
        # Создаем бот с прокси если включен
        if config.USE_PROXY:
            logger.info(f"🔒 Использую прокси: {config.PROXY_URL}")
            connector = ProxyConnector.from_url(config.PROXY_URL, rdns=True)
            bot_session = AiohttpSession(connector=connector)
            bot = Bot(token=config.BOT_TOKEN, session=bot_session)
        else:
            bot = Bot(token=config.BOT_TOKEN)
        
        storage = MemoryStorage()
        dp = Dispatcher(storage=storage)
        
        # Регистрация routers
        dp.include_router(start_router)
        dp.include_router(registration_router)
        dp.include_router(swipe_router)
        dp.include_router(profile_router)
        dp.include_router(matches_router)
        
        # Установка команд
        try:
            await set_bot_commands(bot)
        except Exception as e:
            logger.warning(f"⚠️ Не удалось установить команды бота (проверьте интернет): {e}")
        
        logger.info("🚀 Бот запущен...")
        logger.info(f"📊 База данных: {config.DATABASE_PATH}")
        logger.info(f"👥 Пользователей в системе: {db.get_all_users_count()}")
        
        # Логика повторных попыток с экспоненциальной задержкой
        retry_count = 0
        max_retries = 10
        initial_backoff = 1  # секунды
        
        while retry_count < max_retries:
            try:
                logger.info("📡 Подключение к Telegram API...")
                await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())
                retry_count = 0  # Сброс счетчика при успешном подключении
                
            except (TelegramNetworkError, asyncio.TimeoutError) as e:
                retry_count += 1
                backoff_time = initial_backoff * (2 ** (retry_count - 1))
                
                if retry_count >= max_retries:
                    logger.error(f"❌ Максимальное количество повторных попыток ({max_retries}) исчерпано")
                    raise
                
                logger.warning(
                    f"⚠️ Ошибка подключения (попытка {retry_count}/{max_retries}): {e}\n"
                    f"   ⏳ Переподключение через {backoff_time} сек..."
                )
                await asyncio.sleep(backoff_time)
    
    except Exception as e:
        logger.error(f"❌ Ошибка: {e}")
    finally:
        if bot:
            await bot.session.close()
        logger.info("👋 Бот остановлен")


if __name__ == "__main__":
    asyncio.run(main())
