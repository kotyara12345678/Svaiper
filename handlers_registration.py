"""
Handlers для регистрации пользователей.
"""
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext

from keyboards import (
    get_gender_reply_keyboard,
    get_preferences_gender_keyboard,
    get_age_range_keyboard,
    get_skip_photos_keyboard,
    get_photo_keyboard,
    get_confirmation_keyboard,
    get_main_menu_keyboard,
)
from states import RegistrationState
from database import db

router = Router()


# ==================== NAME ====================


@router.message(RegistrationState.name, F.text == "✅ Далее")
async def name_skip(message: Message, state: FSMContext) -> None:
    """Пропустить ввод имени."""
    await message.answer(
        "Пожалуйста, введи свое имя (или нажми '✅ Далее' еще раз):",
        reply_markup=get_confirmation_keyboard()
    )


@router.message(RegistrationState.name)
async def name_handler(message: Message, state: FSMContext) -> None:
    """Получить имя пользователя."""
    name = message.text.strip()
    
    if len(name) < 2 or len(name) > 50:
        await message.answer(
            "Имя должно содержать от 2 до 50 символов. Попробуй еще раз:",
            reply_markup=get_confirmation_keyboard()
        )
        return
    
    await state.update_data(name=name)
    await state.set_state(RegistrationState.age)
    
    await message.answer(
        f"Спасибо, {name}! 👍\n\n"
        "Теперь введи свой возраст (от 18 до 99):",
        reply_markup=get_confirmation_keyboard()
    )


# ==================== AGE ====================


@router.message(RegistrationState.age)
async def age_handler(message: Message, state: FSMContext) -> None:
    """Получить возраст пользователя."""
    try:
        age = int(message.text.strip())
        
        if age < 18 or age > 99:
            await message.answer(
                "Возраст должен быть от 18 до 99 лет. Попробуй еще раз:",
                reply_markup=get_confirmation_keyboard()
            )
            return
        
        await state.update_data(age=age)
        await state.set_state(RegistrationState.gender)
        
        await message.answer(
            "Выбери свой пол:",
            reply_markup=get_gender_reply_keyboard()
        )
    except ValueError:
        await message.answer(
            "Введи корректный возраст (число):",
            reply_markup=get_confirmation_keyboard()
        )


# ==================== GENDER ====================


@router.message(RegistrationState.gender, F.text.in_(["👨 Мужской", "👩 Женский"]))
async def gender_handler(message: Message, state: FSMContext) -> None:
    """Получить пол пользователя."""
    gender_text = message.text
    gender = "male" if "Мужской" in gender_text else "female"
    
    await state.update_data(gender=gender)
    await state.set_state(RegistrationState.description)
    
    await message.answer(
        "Отлично! Теперь напиши краткое описание о себе (максимум 500 символов):\n\n"
        "Например: Люблю путешествия, кино и готовку. Ищу серьезные отношения.",
        reply_markup=get_confirmation_keyboard()
    )


@router.message(RegistrationState.gender)
async def gender_error(message: Message) -> None:
    """Ошибка при выборе пола."""
    await message.answer(
        "Выбери пол из предложенных вариантов:",
        reply_markup=get_gender_reply_keyboard()
    )


# ==================== DESCRIPTION ====================


@router.message(RegistrationState.description)
async def description_handler(message: Message, state: FSMContext) -> None:
    """Получить описание пользователя."""
    description = message.text.strip()
    
    if len(description) < 10 or len(description) > 500:
        await message.answer(
            "Описание должно содержать от 10 до 500 символов. Попробуй еще раз:",
            reply_markup=get_confirmation_keyboard()
        )
        return
    
    await state.update_data(description=description)
    await state.set_state(RegistrationState.photo)
    
    await message.answer(
        "Спасибо! Теперь загрузи свои фото (максимум 3). "
        "Отправляй фото одно за другим.\n\n"
        "Когда закончишь, нажми 'Готово ✅':",
        reply_markup=get_photo_keyboard()
    )


# ==================== PHOTOS ====================


@router.message(RegistrationState.photo, F.photo)
async def photo_handler(message: Message, state: FSMContext) -> None:
    """Получить фото пользователя."""
    data = await state.get_data()
    photos = data.get("photos", [])
    
    if len(photos) >= 3:
        await message.answer(
            "Ты достиг лимита фото (3). Нажми 'Готово ✅' для продолжения.",
            reply_markup=get_photo_keyboard()
        )
        return
    
    # Получить file_id самого большого формата
    file_id = message.photo[-1].file_id
    photos.append(file_id)
    
    await state.update_data(photos=photos)
    
    await message.answer(
        f"Фото {len(photos)}/3 добавлено! ✅\n\n"
        "Отправь еще фото или нажми 'Готово ✅':",
        reply_markup=get_photo_keyboard()
    )


@router.callback_query(RegistrationState.photo, F.data == "photo:skip")
async def photo_skip(query: CallbackQuery, state: FSMContext) -> None:
    """Пропустить фото."""
    data = await state.get_data()
    photos = data.get("photos", [])
    
    if not photos:
        await query.answer(
            "Добавь хотя бы одно фото!",
            show_alert=True
        )
        return
    
    await query.answer()
    await state.set_state(RegistrationState.preferences)
    await query.message.answer(
        "Какой пол предпочитаешь?",
        reply_markup=get_preferences_gender_keyboard()
    )


@router.callback_query(RegistrationState.photo, F.data == "photo:done")
async def photo_done(query: CallbackQuery, state: FSMContext) -> None:
    """Завершить загрузку фото."""
    data = await state.get_data()
    photos = data.get("photos", [])
    
    if not photos:
        await query.answer(
            "Добавь хотя бы одно фото!",
            show_alert=True
        )
        return
    
    await query.answer()
    await state.set_state(RegistrationState.preferences)
    await query.message.answer(
        "Какой пол предпочитаешь?",
        reply_markup=get_preferences_gender_keyboard()
    )


# ==================== PREFERENCES ====================


@router.callback_query(RegistrationState.preferences, F.data.startswith("pref:"), ~F.data == "pref:back")
async def preferences_gender_handler(query: CallbackQuery, state: FSMContext) -> None:
    """Получить предпочтения по полу."""
    pref = query.data.split(":")[1]
    
    await state.update_data(preferred_gender=pref)
    
    await query.answer()
    await query.message.answer(
        "Выбери предпочитаемый возраст:",
        reply_markup=get_age_range_keyboard()
    )


@router.callback_query(RegistrationState.preferences, F.data == "pref:back")
async def preferences_back(query: CallbackQuery, state: FSMContext) -> None:
    """Вернуться к выбору пола."""
    await query.answer()
    await query.message.answer(
        "Какой пол предпочитаешь?",
        reply_markup=get_preferences_gender_keyboard()
    )


@router.message(RegistrationState.preferences)
async def preferences_age_handler(message: Message, state: FSMContext) -> None:
    """Получить предпочтения по возрасту."""
    text = message.text
    age_ranges = {
        "18-25": (18, 25),
        "25-35": (25, 35),
        "35-50": (35, 50),
        "50+": (50, 99),
        "Любой возраст": (18, 99),
    }
    
    if text not in age_ranges:
        await message.answer(
            "Выбери возраст из предложенных вариантов:",
            reply_markup=get_age_range_keyboard()
        )
        return
    
    min_age, max_age = age_ranges[text]
    await state.update_data(preferred_age_min=min_age, preferred_age_max=max_age)
    
    # Получить все данные и создать профиль
    data = await state.get_data()
    
    user_id = message.from_user.id
    db.create_profile(
        user_id=user_id,
        name=data["name"],
        age=data["age"],
        gender=data["gender"],
        description=data["description"],
        photos=data.get("photos", []),
        preferred_gender=data.get("preferred_gender", "any"),
        preferred_age_min=data["preferred_age_min"],
        preferred_age_max=data["preferred_age_max"],
        username=message.from_user.username or "unknown",
    )
    
    await state.clear()
    
    await message.answer(
        "🎉 Профиль создан!\n\n"
        "Твоя анкета готова. Теперь можешь начинать знакомиться!",
        reply_markup=get_main_menu_keyboard()
    )
