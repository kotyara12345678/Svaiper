# 🏗️ Архитектура Svaiper

## 📊 Общая архитектура

```
┌─────────────────────────────────────────────────────────────┐
│                     TELEGRAM USERS                          │
└───────────────────────┬─────────────────────────────────────┘
                        │
                        │ Bot API Messages
                        ▼
        ┌───────────────────────────────────┐
        │         AIOGRAM ROUTER            │
        │   (Update Dispatcher & Handlers)  │
        └───┬───────────────────────────────┘
            │
    ┌───────┴──────────────┬────────────────────┬──────────────┐
    ▼                      ▼                    ▼              ▼
┌────────┐          ┌──────────────┐    ┌─────────────┐  ┌─────────┐
│ Start  │          │Registration  │    │Swipe        │  │Profile  │
│Handler │          │Handler (FSM) │    │Handler      │  │Handler  │
└────┬───┘          └──────┬───────┘    └──────┬──────┘  └────┬────┘
     │                     │                   │             │
     │                     ▼                   │             │
     │              ┌─────────────┐            │             │
     │              │ FSM States  │            │             │
     │              │ (RegistrSt) │            │             │
     │              └─────────────┘            │             │
     │                                         │             │
     └─────────────────┬──────────────────────┴─────────────┘
                       │
                       ▼
            ┌─────────────────────────┐
            │   KEYBOARDS MODULE      │
            │ (Inline & Reply)        │
            └──────────┬──────────────┘
                       │
                       ▼
        ┌──────────────────────────────┐
        │      DATABASE (DB)           │
        │   (JSON Storage + Methods)   │
        └──────────────────────────────┘
                       │
                       ▼
            ┌─────────────────────────┐
            │   dating_bot.json       │
            │  (Persistent Storage)   │
            └─────────────────────────┘
```

## 🔄 Data Flow

### 1. Регистрация пользователя

```
/start
   │
   ▼
User exists?
   ├─ YES → Show Main Menu
   └─ NO  ▼
        Show Name Input
        │
        ▼
       Name FSM State
        │
        ├─ Validate (2-50 chars)
        │
        └─ Save to state → Show Age Input
                │
                ▼
               Age FSM State
                │
                ├─ Validate (18-99)
                │
                └─ Save to state → Show Gender Choice
                        │
                        ▼
                       Gender FSM State
                        │
                        └─ Save to state → Show Description Input
                                │
                                ▼
                               Description FSM State
                                │
                                ├─ Validate (10-500 chars)
                                │
                                └─ Save to state → Show Photo Upload
                                        │
                                        ▼
                                       Photo FSM State
                                        │
                                        ├─ Save file_id (max 3)
                                        │
                                        └─ When done → Show Preferences
                                                │
                                                ▼
                                           Preferences FSM State
                                                │
                                                ├─ Save gender pref
                                                ├─ Save age range pref
                                                │
                                                ▼
                                        ✅ Profile Created
                                        ├─ db.create_profile()
                                        ├─ Clear FSM state
                                        │
                                        └─ Show Main Menu
```

### 2. Свайпинг (Просмотр анкет)

```
🔍 Искать анкеты
   │
   ▼
Set SwipeState.browsing
   │
   ▼
db.get_candidates(user_id)
   │
   ├─ Filter: not self
   ├─ Filter: not viewed
   ├─ Filter: matches preferences
   │
   ▼
Show First Profile
   │
   ├─ Show photo
   ├─ Show name, age, description
   ├─ Show preferences
   │
   └─ Save current_candidate_id to state
        │
        ▼
    User presses:
        ├─ ❤️ Like
        │   │
        │   ├─ db.add_like(user_id, candidate_id)
        │   │
        │   ├─ Check db._match_exists()
        │   │   ├─ YES → Show "Match!" alert
        │   │   └─ NO  → Show "Like added"
        │   │
        │   └─ Show next profile
        │
        └─ 👎 Dislike
            │
            ├─ Add to "viewed" list
            │
            └─ Show next profile
```

### 3. Матчи и Чаты

```
❤️ Мои матчи
   │
   ▼
db.get_user_matches(user_id)
   │
   ▼
Show matches list
   │
   ├─ User selects match
   │
   ▼
Show match details
   │
   ├─ Show photo & info
   │
   ├─ Button: 💬 Write
   │
   ▼
Set ChatState.chatting
   │
   ├─ Save chat_user_id to state
   │
   ├─ db.get_chat_messages(user_id, chat_id)
   │
   └─ Show message history
        │
        ▼
    User types message
        │
        ├─ db.add_message(user_id, chat_id, text)
        │
        ├─ Save to DB
        │
        └─ Show updated chat
```

## 📦 Модули и их зависимости

```
main.py
  │
  ├─ aiogram (Router, Bot, Dispatcher)
  │
  ├─ config.py
  │  └─ config: Config dataclass
  │
  ├─ database.py
  │  └─ db: Database instance
  │
  ├─ handlers_start.py
  │  ├─ keyboards.py
  │  ├─ states.py
  │  └─ database.py
  │
  ├─ handlers_registration.py
  │  ├─ keyboards.py
  │  ├─ states.py
  │  └─ database.py
  │
  ├─ handlers_swipe.py
  │  ├─ keyboards.py
  │  ├─ states.py
  │  └─ database.py
  │
  ├─ handlers_profile.py
  │  ├─ keyboards.py
  │  ├─ states.py
  │  └─ database.py
  │
  └─ handlers_matches.py
     ├─ keyboards.py
     ├─ states.py
     └─ database.py
```

## 🗄️ БД структура

### Профили (profiles)

```json
{
  "123456789": {
    "user_id": 123456789,
    "name": "Иван",
    "age": 28,
    "gender": "male",
    "description": "Люблю путешествия...",
    "photos": ["AgAD...file_id...", "AgAD...file_id..."],
    "created_at": "2026-04-19T10:00:00",
    "preferred_gender": "female",
    "preferred_age_min": 20,
    "preferred_age_max": 35
  }
}
```

### Лайки (likes)

```json
[
  {
    "from_user_id": 123,
    "to_user_id": 456,
    "timestamp": "2026-04-19T10:10:00"
  },
  {
    "from_user_id": 456,
    "to_user_id": 123,
    "timestamp": "2026-04-19T10:15:00"  ← Match occurred!
  }
]
```

### Матчи (matches)

```json
[
  {
    "user_id_1": 123,
    "user_id_2": 456,
    "created_at": "2026-04-19T10:15:00"
  }
]
```

### Сообщения (messages)

```json
[
  {
    "from_user_id": 123,
    "to_user_id": 456,
    "text": "Привет!",
    "timestamp": "2026-04-19T10:20:00"
  },
  {
    "from_user_id": 456,
    "to_user_id": 123,
    "text": "Привет! 👋",
    "timestamp": "2026-04-19T10:21:00"
  }
]
```

## 🎯 FSM States Diagram

```
                    ┌─────────────────────────┐
                    │  RegistrationState      │
                    └─────────────────────────┘
                               │
                    ┌──────────┼──────────┐
                    │          │          │
                    ▼          ▼          ▼
                  name       age      gender
                    │          │          │
                    └────┬─────┴────┬─────┘
                         │          │
                         ▼          ▼
                   description    photo
                         │          │
                         └────┬─────┘
                              │
                              ▼
                        preferences
                              │
                              ▼
                       [Profile Created]
                              │
                    ┌─────────┴────────┐
                    │                  │
                    ▼                  ▼
            SwipeState.browsing  ChatState.chatting
                    │                  │
                    ▼                  ▼
              [Swiping UI]        [Chat UI]
```

## 🔐 Валидация слои

```
User Input
    │
    ▼
Handler Validation
    ├─ Type check (int, str)
    ├─ Length check
    ├─ Range check (age 18-99)
    │
    ▼
Database.add_* Validation
    ├─ Unique check (duplicates)
    ├─ FK check (exists?)
    │
    ▼
File I/O Safety
    ├─ JSON encoding
    ├─ File write error handling
    │
    ▼
✅ Safe in Storage
```

## ⚡ Performance Considerations

### Current (MVP)

```
Operation: Get candidates
Time: O(n) = scan all profiles
     └─ Check preferences for each
     └─ Check viewed status for each

Space: O(all_data) = everything in memory + file
```

### Optimized (Production)

```
Operation: Get candidates
Time: O(1) = indexed query
     └─ PostgreSQL with indexes on (gender, age, user_id)

Space: O(current_page) = pagination
       └─ Only load 10 profiles at a time
```

## 🔄 Request/Response Cycle

```
Telegram → Aiogram → Router
                       │
                       ├─ Match filter (CommandStart, F.text, etc.)
                       │
                       ├─ Check FSM state
                       │
                       ▼
                    Handler Function
                       │
    ├─ Validate input
    │
    ├─ Call Database methods
    │
    ├─ Update FSM state (if needed)
    │
    ├─ Build response message
    │
    ├─ Build keyboards
    │
    └─ Send via bot.api
        │
        ▼
    message.answer()
    query.answer()
    query.message.answer()
        │
        ▼
    Telegram Server
        │
        ▼
    User sees message
```

## 🎨 UI/UX Flow

```
┌──────────────────┐
│ /start           │
├──────────────────┤
│ Привет!          │
│ [Profile exist?] │
├──────────────────┤
│ [Кнопки меню]    │
└──────────────────┘
        │
        ├─ 🔍 Искать
        │   └─ SwipeState
        │
        ├─ 👤 Профиль
        │   └─ Show profile
        │
        ├─ ❤️ Матчи
        │   └─ List with buttons
        │
        ├─ 💬 Чаты
        │   └─ ChatState
        │
        └─ ⚙️ Настройки
            └─ ProfileEditState
```

---

**Architecture Version**: 1.0  
**Last Updated**: 2026-04-19  
**Status**: MVP ✅
