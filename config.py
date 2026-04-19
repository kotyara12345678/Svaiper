"""
Конфигурация бота знакомств.
"""
import os
from dataclasses import dataclass


@dataclass
class Config:
    """Конфигурация приложения."""
    
    # Токен бота (получить у @BotFather в Telegram)
    # Установи переменную окружения BOT_TOKEN или замени здесь
    BOT_TOKEN: str = os.getenv("BOT_TOKEN", "8349545398:AAHKQaZ_lYz37w6BqDPWRDVQnsiaB69ur-U")
    
    # Путь к файлу базы данных (JSON)
    DATABASE_PATH: str = "dating_bot.json"
    
    # Максимальное количество фото в анкете
    MAX_PHOTOS: int = 3
    
    # Ограничения по возрасту
    MIN_AGE: int = 18
    MAX_AGE: int = 99
    
    # Настройки прокси для Telegram API
    # Используйте SOCKS5 для V2Ray/Xray: socks5://127.0.0.1:10808
    # Или HTTP: http://127.0.0.1:10809
    PROXY_URL: str = os.getenv("PROXY_URL", "socks5://127.0.0.1:10808")
    USE_PROXY: bool = os.getenv("USE_PROXY", "false").lower() == "true"


config = Config()

# Проверка конфигурации
if config.BOT_TOKEN == "YOUR_BOT_TOKEN_HERE":
    raise ValueError(
        "❌ BOT_TOKEN не установлен!\n"
        "Установи переменную окружения BOT_TOKEN или отредактируй config.py"
    )
