"""
Машина состояний (FSM) для регистрации пользователя.
"""
from aiogram.filters import StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup


class RegistrationState(StatesGroup):
    """Состояния регистрации."""
    name = State()          # Ввод имени
    age = State()           # Ввод возраста
    gender = State()        # Выбор пола
    description = State()   # Ввод описания
    photo = State()         # Загрузка фото
    preferences = State()   # Настройка предпочтений


class SwipeState(StatesGroup):
    """Состояния просмотра анкет."""
    browsing = State()      # Пользователь просматривает анкеты


class ChatState(StatesGroup):
    """Состояния чата."""
    chatting = State()      # Пользователь в чате
    selecting_chat = State()  # Выбор чата


class ProfileEditState(StatesGroup):
    """Состояния редактирования профиля."""
    editing = State()
    uploading_photos = State()
    editing_preferences = State()