"""
Handlers для команды /start и главного меню.
"""
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext

from keyboards import get_main_menu_keyboard, get_confirmation_keyboard
from states import RegistrationState
from database import db

router = Router()


@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext) -> None:
    """Обработчик команды /start."""
    user_id = message.from_user.id
    
    # Проверить, зарегистрирован ли пользователь
    if db.user_exists(user_id):
        await state.clear()
        await message.answer(
            f"👋 Привет, {message.from_user.first_name}!\n\n"
            "Добро пожаловать в бот знакомств Svaiper!\n\n"
            "Выбери действие:",
            reply_markup=get_main_menu_keyboard()
        )
    else:
        # Начать регистрацию
        await state.set_state(RegistrationState.name)
        await message.answer(
            f"👋 Привет, {message.from_user.first_name}!\n\n"
            "Добро пожаловать в Svaiper - бот для знакомств!\n\n"
            "Давайте создадим твой профиль. Как тебя зовут?",
            reply_markup=get_confirmation_keyboard()
        )


@router.message(F.text == "❌ Отмена")
async def cmd_cancel(message: Message, state: FSMContext) -> None:
    """Отмена текущего действия."""
    await state.clear()
    
    if db.user_exists(message.from_user.id):
        await message.answer(
            "Отменено. Вернемся в меню.",
            reply_markup=get_main_menu_keyboard()
        )
    else:
        await message.answer(
            "Регистрация отменена. Используй /start для начала."
        )


@router.callback_query(F.data == "menu:back")
async def menu_back(query: CallbackQuery, state: FSMContext) -> None:
    """Вернуться в главное меню."""
    await state.clear()
    await query.message.answer(
        "Вернемся в меню.",
        reply_markup=get_main_menu_keyboard()
    )
    await query.answer()
