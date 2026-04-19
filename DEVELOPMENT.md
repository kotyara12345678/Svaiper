# Документация для разработчиков Svaiper

## 📚 Архитектура проекта

### 1. **Модульная структура handlers**

Каждый handler модуль отвечает за определённый функционал:

```
handlers_start.py        → /start, главное меню
handlers_registration.py → Создание профиля (FSM)
handlers_swipe.py        → Просмотр анкет
handlers_profile.py      → Профиль и редактирование
handlers_matches.py      → Матчи и чаты
```

### 2. **Диспетчер (Dispatcher)**

Диспетчер в `main.py` регистрирует все router'ы:

```python
dp.include_router(start_router)
dp.include_router(registration_router)
dp.include_router(swipe_router)
dp.include_router(profile_router)
dp.include_router(matches_router)
```

### 3. **FSM States**

Машина состояний управляет потоком регистрации и редактирования:

```python
RegistrationState.name 
  → RegistrationState.age
  → RegistrationState.gender
  → RegistrationState.description
  → RegistrationState.photo
  → RegistrationState.preferences
```

## 🗄️ База данных

### JSON структура

```
dating_bot.json
├── profiles      # Словарь профилей {user_id: profile_data}
├── likes         # Список лайков
├── matches       # Список матчей
└── messages      # История сообщений
```

### Методы Database класса

```python
# Profile operations
db.create_profile()          # Создать профиль
db.get_profile(user_id)      # Получить профиль
db.update_profile()          # Обновить данные
db.delete_profile()          # Удалить профиль

# Like operations
db.add_like(from_id, to_id)  # Добавить лайк
db.has_liked(from_id, to_id) # Проверить лайк
db.get_likes_by_user()       # Лайки пользователя

# Match operations
db.get_user_matches()        # Список матчей
db.get_match_count()         # Количество матчей

# Message operations
db.add_message()             # Добавить сообщение
db.get_chat_messages()       # История чата

# Search operations
db.get_candidates()          # Кандидаты для свайпа
```

## 🎨 Клавиатуры

### Reply Keyboards (стандартные)

```python
get_main_menu_keyboard()       # Главное меню
get_gender_reply_keyboard()    # Выбор пола
get_profile_edit_keyboard()    # Редактирование
get_confirmation_keyboard()    # Подтверждение
```

### Inline Keyboards (кнопки)

```python
get_swipe_keyboard()           # Лайк/Дизлайк
get_profile_actions_keyboard() # Действия с профилем
get_matches_keyboard()         # Список матчей
get_match_detail_keyboard()    # Деталь матча
```

## 🔄 Workflow регистрации

```
/start
  ↓
Пользователь зарегистрирован?
  ├─ ДА → Главное меню
  └─ НЕТ → Начало регистрации
      ↓
      Ввод имени
      ↓
      Ввод возраста
      ↓
      Выбор пола
      ↓
      Ввод описания
      ↓
      Загрузка фото (до 3)
      ↓
      Выбор предпочтений
      ↓
      Профиль создан! ✅
      ↓
      Главное меню
```

## 🎬 Workflow свайпинга

```
Выбрать "🔍 Искать анкеты"
  ↓
Получить кандидатов (не просмотренные)
  ↓
Показать первого кандидата
  ↓
Пользователь выбирает:
  ├─ ❤️ Лайк
  │   ├─ Матч? ДА → Уведомление
  │   └─ НЕТ → Далее
  └─ 👎 Дизлайк
      └─ Далее
  ↓
Показать следующего кандидата
```

## 💬 Workflow чатов

```
Выбрать матч
  ↓
Открыть чат
  ↓
Показать историю сообщений
  ↓
Пользователь отправляет текст
  ↓
Сообщение сохранено
  ↓
Показать обновленный чат
```

## 🔐 Валидация данных

### Имя
- Минимум 2 символа
- Максимум 50 символов
- Любые символы (кроме управляющих)

### Возраст
- Минимум 18
- Максимум 99
- Только целые числа

### Описание
- Минимум 10 символов
- Максимум 500 символов
- Любой текст

### Фото
- Максимум 3 файла
- Используется `file_id` из Telegram
- Форматы: JPG, PNG, GIF (любые, поддерживаемые Telegram)

## 🔍 Алгоритм поиска кандидатов

```python
def get_candidates(user_id):
    candidates = []
    
    for profile in all_profiles:
        # Исключить самого себя
        if profile.id == user_id:
            continue
        
        # Исключить уже просмотренные
        if already_viewed(user_id, profile.id):
            continue
        
        # Проверить предпочтения обоих
        if matches_preferences(user_profile, profile):
            candidates.append(profile.id)
    
    return candidates[:limit]
```

### Проверка предпочтений

1. **Пол кандидата** должен совпадать с предпочтениями пользователя
2. **Возраст кандидата** должен быть в диапазоне предпочтений
3. **Обратные предпочтения**: пол и возраст пользователя должны совпадать с предпочтениями кандидата

## 🚀 Добавление новых функций

### Пример: Добавить "Блокировку пользователя"

**1. Обновить database.py:**

```python
@dataclass
class Block:
    from_user_id: int
    to_user_id: int
    timestamp: str

class Database:
    def __init__(self):
        self.blocks: List[Dict] = []
    
    def block_user(self, from_id: int, to_id: int) -> bool:
        if self.is_blocked(from_id, to_id):
            return False
        block = Block(from_id, to_id)
        self.blocks.append(asdict(block))
        self._save()
        return True
    
    def is_blocked(self, from_id: int, to_id: int) -> bool:
        return any(b["from_user_id"] == from_id and b["to_user_id"] == to_id 
                  for b in self.blocks)
```

**2. Обновить handlers_matches.py:**

```python
@router.callback_query(F.data.startswith("block:"))
async def block_user(query: CallbackQuery) -> None:
    user_id = int(query.data.split("_")[1])
    db.block_user(query.from_user.id, user_id)
    await query.answer("Пользователь заблокирован")
```

**3. Обновить фильтрацию в get_candidates:**

```python
def get_candidates(self, user_id: int) -> List[int]:
    candidates = []
    for profile_id in all_profiles:
        if self.is_blocked(user_id, profile_id):
            continue
        # ... остальная логика
```

## 🧪 Тестирование

### Локальное тестирование

```bash
# Активировать venv
source venv/bin/activate  # или venv\Scripts\activate на Windows

# Запустить бота
python main.py
```

### Проверка синтаксиса

```bash
python -m py_compile *.py
```

### Запуск с отладкой

```bash
export BOT_TOKEN="YOUR_TOKEN"
python -u main.py  # -u = unbuffered output
```

## 📊 Производительность

### Текущие ограничения (MVP)

- JSON не индексируется → O(n) для поиска
- Все данные в памяти + файл
- Синхронизация файла на каждую операцию

### Оптимизация (для production)

```python
# Добавить кэширование
cache = {}

def get_profile(user_id):
    if user_id not in cache:
        cache[user_id] = db.get_profile(user_id)
    return cache[user_id]

# Использовать батчинг для сохранения
def save_batch():
    db._save()  # Вызвать один раз вместо множества раз
```

## 🐛 Отладка

### Включить логирование

```python
import logging

logging.basicConfig(
    level=logging.DEBUG,  # Изменить с INFO на DEBUG
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
```

### Вывести состояние БД

```python
import json

# Вывести все профили
print(json.dumps(db.profiles, ensure_ascii=False, indent=2))

# Вывести статистику
print(f"Профилей: {len(db.profiles)}")
print(f"Лайков: {len(db.likes)}")
print(f"Матчей: {len(db.matches)}")
print(f"Сообщений: {len(db.messages)}")
```

## 📝 Код стиль

- **Docstrings**: На всех функциях и классах
- **Type hints**: На всех параметрах и возвращаемых значениях
- **Комментарии**: На сложной логике
- **Имена переменных**: Понятные, на английском
- **Длина функции**: < 50 строк (разбивать на подфункции)

## 🔗 Полезные ссылки

- [aiogram документация](https://docs.aiogram.dev/)
- [Telegram Bot API](https://core.telegram.org/bots/api)
- [FSM в aiogram](https://docs.aiogram.dev/en/latest/dispatcher/fsm/)
- [Python asyncio](https://docs.python.org/3/library/asyncio.html)

## 🤝 Контрибьютинг

1. Создай свою ветку
2. Добавь функцию с docstrings и type hints
3. Протестируй локально
4. Сделай PR с описанием

---

**Happy coding! 🚀**
