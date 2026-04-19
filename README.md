# Svaiper - Telegram Dating Bot MVP

Минимально жизнеспособный продукт (MVP) Telegram-бота для знакомств с функциями свайпинга, матчей и чатов.

## 🎯 Возможности

- ✅ **Регистрация пользователей** - создание профиля с фото, описанием и предпочтениями
- ✅ **Свайпинг** - просмотр анкет с лайком/дизлайком  
- ✅ **Матчи** - взаимные лайки (когда двум нравится друг другу)
- ✅ **Чаты** - обмен сообщениями между матчами
- ✅ **Редактирование профиля** - изменение данных, фото, предпочтений
- ✅ **Простая база данных** - JSON для хранения (без сложной инфраструктуры)

## 🛠️ Технологический стек

- **Python 3.8+**
- **aiogram 3.x** - современный Telegram Bot API wrapper
- **JSON** - для хранения данных (MVP)
- **Asyncio** - асинхронная архитектура

## 📋 Требования

- Python 3.8 или выше
- Токен Telegram бота (от [@BotFather](https://t.me/BotFather))

## 🚀 Установка и запуск

### 1. Клонирование проекта

```bash
git clone <repository>
cd svaiper
```

### 2. Создание виртуального окружения

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/macOS
python3 -m venv venv
source venv/bin/activate
```

### 3. Установка зависимостей

```bash
pip install -r requirements.txt
```

### 4. Настройка токена

**Вариант 1: Через переменную окружения**

```bash
# Windows (PowerShell)
$env:BOT_TOKEN = "YOUR_BOT_TOKEN_HERE"

# Windows (CMD)
set BOT_TOKEN=YOUR_BOT_TOKEN_HERE

# Linux/macOS
export BOT_TOKEN="YOUR_BOT_TOKEN_HERE"
```

**Вариант 2: Редактирование config.py**

Отредактируй `config.py` и замени `YOUR_BOT_TOKEN_HERE` на свой токен:

```python
BOT_TOKEN: str = os.getenv("BOT_TOKEN", "YOUR_BOT_TOKEN_HERE")
```

### 5. Запуск бота

```bash
python main.py
```

Если всё работает, увидишь:
```
🚀 Бот запущен...
📊 База данных: dating_bot.json
👥 Пользователей в системе: 0
```

## 📱 Как использовать

1. **Найди бота в Telegram** и нажми `/start`
2. **Создай профиль** - введи имя, возраст, описание и загрузи фото
3. **Установи предпочтения** - выбери пол и возраст, который ты ищешь
4. **Свайпи анкеты** - нажимай ❤️ (лайк) или 👎 (дизлайк)
5. **Получай матчи** - когда оба дали лайк, это матч!
6. **Общайся** - отправляй сообщения своим матчам

## 📁 Структура проекта

```
svaiper/
├── main.py                    # Главный файл запуска
├── config.py                  # Конфигурация
├── database.py                # Работа с БД (JSON)
├── states.py                  # FSM состояния
├── keyboards.py               # Клавиатуры (inline & reply)
├── handlers_start.py          # Обработчики /start и меню
├── handlers_registration.py   # Регистрация пользователя
├── handlers_swipe.py          # Свайпинг анкет
├── handlers_profile.py        # Профиль и редактирование
├── handlers_matches.py        # Матчи и чаты
├── dating_bot.json            # БД (создается автоматически)
├── requirements.txt           # Зависимости
└── README.md                  # Этот файл
```

## 🗂️ Архитектура

### Database (`database.py`)

- `Profile` - анкета пользователя (имя, возраст, пол, описание, фото, предпочтения)
- `Like` - лайк от пользователя к другому
- `Match` - взаимный лайк
- `Message` - сообщение в чате

Класс `Database` управляет всеми операциями с данными:
- CRUD операции для профилей
- Лайки и матчи
- Сообщения в чатах
- Поиск кандидатов с фильтрацией

### FSM States (`states.py`)

- `RegistrationState` - создание профиля (имя → возраст → пол → описание → фото → предпочтения)
- `SwipeState` - просмотр анкет
- `ChatState` - обмен сообщениями
- `ProfileEditState` - редактирование профиля

### Handlers

Каждый модуль отвечает за определённый функционал:
- `handlers_start.py` - команда `/start` и главное меню
- `handlers_registration.py` - процесс регистрации (FSM)
- `handlers_swipe.py` - просмотр и свайпинг
- `handlers_profile.py` - профиль и редактирование
- `handlers_matches.py` - матчи и чаты

## 📊 Данные (JSON структура)

```json
{
  "profiles": {
    "123456789": {
      "user_id": 123456789,
      "name": "Иван",
      "age": 28,
      "gender": "male",
      "description": "Люблю путешествия...",
      "photos": ["AgAD...file_id..."],
      "preferred_gender": "female",
      "preferred_age_min": 20,
      "preferred_age_max": 35
    }
  },
  "likes": [
    {
      "from_user_id": 123456789,
      "to_user_id": 987654321,
      "timestamp": "2026-04-19T10:30:00"
    }
  ],
  "matches": [
    {
      "user_id_1": 123456789,
      "user_id_2": 987654321,
      "created_at": "2026-04-19T10:35:00"
    }
  ],
  "messages": [
    {
      "from_user_id": 123456789,
      "to_user_id": 987654321,
      "text": "Привет!",
      "timestamp": "2026-04-19T10:40:00"
    }
  ]
}
```

## 🔒 Безопасность

- Токен бота хранится в переменной окружения (не в коде)
- Все user_id являются целыми числами (защита от инъекций)
- FSM-валидация всех пользовательских данных
- JSON-base обеспечивает изоляцию от SQL-инъекций

## 🐛 Известные ограничения MVP

- БД хранится в JSON (годится только для MVP/тестирования)
- Нет аутентификации через OAuth
- Нет верификации фото
- Нет блокировки пользователей
- Нет модерации контента
- История сообщений хранится локально (потеряется при перезапуске в памяти)

## 🚧 Возможные расширения

1. **PostgreSQL БД** - вместо JSON
2. **Redis кэш** - для быстрого доступа к данным
3. **Модерация** - проверка фото и текста
4. **Уведомления** - push-уведомления о матчах
5. **Analytics** - статистика по свайпам
6. **Админ-панель** - управление пользователями
7. **API** - REST API для клиентов
8. **Docker** - контейнеризация
9. **Языки** - многоязычная поддержка
10. **Платежи** - премиум-функции (Stripe/YooKassa)

## 📝 Примеры кода

### Создание профиля

```python
from database import db

db.create_profile(
    user_id=123456789,
    name="Иван",
    age=28,
    gender="male",
    description="Люблю путешествия",
    photos=["AgAD...file_id..."],
    preferred_gender="female",
    preferred_age_min=20,
    preferred_age_max=35
)
```

### Добавление лайка и проверка матча

```python
db.add_like(from_user_id=123, to_user_id=456)

if db._match_exists(123, 456):
    print("Это матч! 💕")
```

### Получение кандидатов

```python
candidates = db.get_candidates(user_id=123, limit=10)
for candidate_id in candidates:
    profile = db.get_profile(candidate_id)
    print(f"{profile['name']}, {profile['age']}")
```

## 🤝 Contributing

Это учебный проект. Feel free to fork и экспериментировать!

## 📄 Лицензия

MIT License - используй свободно

## 💬 Поддержка

Если есть вопросы или ошибки, создай Issue в репозитории.

## 🎓 Об проекте

Создан как MVP Telegram-бота знакомств на Python с использованием современного aiogram 3.x.
Демонстрирует best practices в разработке Telegram ботов:
- Асинхронная архитектура
- FSM для управления состояниями
- Модульная структура handlers
- Type hints везде
- Чистая архитектура

---

**Автор:** Senior Backend Developer  
**Дата:** апрель 2026  
**Язык:** Python 3.8+  
**Telegram Bot API:** aiogram 3.x
#   S v a i p e r  
 