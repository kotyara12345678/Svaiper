"""
Handlers для просмотра и редактирования профиля.
"""
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext

from keyboards import (
    get_main_menu_keyboard,
    get_profile_edit_keyboard,
    get_profile_actions_keyboard,
    get_gender_reply_keyboard,
    get_age_range_keyboard,
    get_skip_photos_keyboard,
    get_photo_keyboard,
    get_preferences_gender_keyboard,
    get_confirmation_keyboard,
    get_settings_keyboard,
    get_confirm_delete_keyboard,
)
from states import ProfileEditState
from database import db

router = Router()


@router.message(F.text == "👤 Мой профиль")
async def show_profile(message: Message, state: FSMContext) -> None:
    """Показать профиль пользователя."""
    user_id = message.from_user.id
    
    if not db.user_exists(user_id):
        await message.answer(
            "Профиль не создан. Используй /start"
        )
        return
    
    profile = db.get_profile(user_id)
    matches_count = db.get_match_count(user_id)
    
    profile_text = f"""
<b>👤 {profile['name']}</b>
Возраст: {profile['age']}
Пол: {'👨 Мужской' if profile['gender'] == 'male' else '👩 Женский'}

<b>📝 О себе:</b>
{profile['description']}

<b>❤️ Предпочтения:</b>
Ищет: {get_gender_display(profile['preferred_gender'])}
Возраст: {profile['preferred_age_min']}-{profile['preferred_age_max']} лет

<b>📊 Статистика:</b>
💕 Лайки: {matches_count}
"""
    
    if profile.get("photos"):
        await message.answer_photo(
            photo=profile["photos"][0],
            caption=profile_text,
            parse_mode="HTML",
            reply_markup=get_profile_actions_keyboard()
        )
    else:
        await message.answer(
            profile_text,
            parse_mode="HTML",
            reply_markup=get_profile_actions_keyboard()
        )


def get_gender_display(gender: str) -> str:
    """Получить отображение пола."""
    gender_map = {
        "male": "👨 Мужчин",
        "female": "👩 Женщин",
        "any": "👥 Любых",
    }
    return gender_map.get(gender, "👥 Любых")


@router.callback_query(F.data == "profile:edit")
async def edit_profile(query: CallbackQuery, state: FSMContext) -> None:
    """Начать редактирование профиля."""
    await query.answer()
    await state.set_state(ProfileEditState.editing)
    await query.message.answer(
        "Что ты хочешь изменить?",
        reply_markup=get_profile_edit_keyboard()
    )


@router.message(ProfileEditState.editing, F.text == "✏️ Изменить имя")
async def edit_name_start(message: Message, state: FSMContext) -> None:
    """Начать изменение имени."""
    await state.update_data(editing_field="name")
    await message.answer(
        "Введи новое имя:",
        reply_markup=get_confirmation_keyboard()
    )


@router.message(ProfileEditState.editing, F.text == "🔢 Изменить возраст")
async def edit_age_start(message: Message, state: FSMContext) -> None:
    """Начать изменение возраста."""
    await state.update_data(editing_field="age")
    await message.answer(
        "Введи новый возраст:",
        reply_markup=get_confirmation_keyboard()
    )


@router.message(ProfileEditState.editing, F.text == "📝 Изменить описание")
async def edit_description_start(message: Message, state: FSMContext) -> None:
    """Начать изменение описания."""
    await state.update_data(editing_field="description")
    await message.answer(
        "Введи новое описание:",
        reply_markup=get_confirmation_keyboard()
    )


@router.message(ProfileEditState.editing, F.text == "📸 Изменить фото")
async def edit_photos_start(message: Message, state: FSMContext) -> None:
    """Начать изменение фото."""
    user_id = message.from_user.id
    profile = db.get_profile(user_id)
    
    # Сохранить старые фото перед очисткой
    old_photos = profile.get("photos", [])
    await state.update_data(old_photos=old_photos)
    
    db.clear_photos(user_id)
    
    await state.set_state(ProfileEditState.uploading_photos)
    await message.answer(
        "Отправляй новые фото (максимум 3):",
        reply_markup=get_photo_keyboard()
    )


@router.message(ProfileEditState.editing, F.text == "⚙️ Предпочтения")
async def edit_preferences_start(message: Message, state: FSMContext) -> None:
    """Начать изменение предпочтений."""
    await state.set_state(ProfileEditState.editing_preferences)
    await message.answer(
        "Какой пол предпочитаешь?",
        reply_markup=get_preferences_gender_keyboard()
    )


@router.message(ProfileEditState.editing, F.text == "🔙 Назад")
async def edit_cancel(message: Message, state: FSMContext) -> None:
    """Отмена редактирования."""
    await state.clear()
    await message.answer(
        "Вернемся в меню.",
        reply_markup=get_main_menu_keyboard()
    )


@router.message(ProfileEditState.uploading_photos, F.text == "🔙 Назад")
async def edit_photos_cancel_text(message: Message, state: FSMContext) -> None:
    """Отмена загрузки фото (текстовая кнопка)."""
    user_id = message.from_user.id
    data = await state.get_data()
    old_photos = data.get("old_photos", [])
    
    # Восстановить старые фото
    if old_photos:
        db.clear_photos(user_id)
        for photo_id in old_photos:
            db.add_photo(user_id, photo_id)
    
    await state.set_state(ProfileEditState.editing)
    await message.answer(
        "Что ты хочешь изменить?",
        reply_markup=get_profile_edit_keyboard()
    )


@router.callback_query(ProfileEditState.uploading_photos, F.data == "photo:back")
async def edit_photos_cancel_callback(query: CallbackQuery, state: FSMContext) -> None:
    """Отмена загрузки фото (callback кнопка)."""
    user_id = query.from_user.id
    data = await state.get_data()
    old_photos = data.get("old_photos", [])
    
    # Восстановить старые фото
    if old_photos:
        db.clear_photos(user_id)
        for photo_id in old_photos:
            db.add_photo(user_id, photo_id)
    
    await query.answer()
    await state.set_state(ProfileEditState.editing)
    await query.message.answer(
        "Что ты хочешь изменить?",
        reply_markup=get_profile_edit_keyboard()
    )


@router.callback_query(ProfileEditState.uploading_photos, F.data == "photo:skip")
async def edit_photos_skip(query: CallbackQuery, state: FSMContext) -> None:
    """Пропустить загрузку фото."""
    user_id = query.from_user.id
    profile = db.get_profile(user_id)
    
    if not profile.get("photos"):
        await query.answer("Добавь хотя бы одно фото!", show_alert=True)
        return
    
    await query.answer()
    await state.clear()
    await query.message.answer(
        "✅ Фото обновлены!",
        reply_markup=get_main_menu_keyboard()
    )


@router.callback_query(ProfileEditState.editing_preferences, F.data == "pref:back")
async def edit_preferences_cancel_callback(query: CallbackQuery, state: FSMContext) -> None:
    """Отмена редактирования предпочтений (callback)."""
    await query.answer()
    await state.set_state(ProfileEditState.editing)
    await query.message.answer(
        "Что ты хочешь изменить?",
        reply_markup=get_profile_edit_keyboard()
    )


@router.message(ProfileEditState.editing)
async def edit_field_value(message: Message, state: FSMContext) -> None:
    """Получить новое значение поля."""
    data = await state.get_data()
    field = data.get("editing_field")
    
    user_id = message.from_user.id
    
    if field == "name":
        name = message.text.strip()
        if len(name) < 2 or len(name) > 50:
            await message.answer("Имя должно содержать от 2 до 50 символов.")
            return
        db.update_profile(user_id, name=name)
        await message.answer("✅ Имя изменено!", reply_markup=get_main_menu_keyboard())
    
    elif field == "age":
        try:
            age = int(message.text.strip())
            if age < 18 or age > 99:
                await message.answer("Возраст должен быть от 18 до 99.")
                return
            db.update_profile(user_id, age=age)
            await message.answer("✅ Возраст изменен!", reply_markup=get_main_menu_keyboard())
        except ValueError:
            await message.answer("Введи корректный возраст (число).")
            return
    
    elif field == "description":
        description = message.text.strip()
        if len(description) < 10 or len(description) > 500:
            await message.answer("Описание должно содержать от 10 до 500 символов.")
            return
        db.update_profile(user_id, description=description)
        await message.answer("✅ Описание изменено!", reply_markup=get_main_menu_keyboard())
    
    await state.clear()


@router.message(ProfileEditState.uploading_photos, F.photo)
async def edit_photo_add(message: Message, state: FSMContext) -> None:
    """Добавить фото при редактировании."""
    user_id = message.from_user.id
    file_id = message.photo[-1].file_id
    
    if db.add_photo(user_id, file_id):
        photos_count = len(db.get_profile(user_id).get("photos", []))
        await message.answer(
            f"✅ Фото {photos_count}/3 добавлено!"
        )
    else:
        await message.answer("Лимит фото достигнут.")


@router.callback_query(ProfileEditState.uploading_photos, F.data == "photo:done")
async def edit_photos_done(query: CallbackQuery, state: FSMContext) -> None:
    """Завершить загрузку фото."""
    user_id = query.from_user.id
    profile = db.get_profile(user_id)
    
    if not profile.get("photos"):
        await query.answer("Добавь хотя бы одно фото!", show_alert=True)
        return
    
    await query.answer()
    await state.clear()
    await query.message.answer(
        "✅ Фото обновлены!",
        reply_markup=get_main_menu_keyboard()
    )


@router.callback_query(ProfileEditState.editing_preferences, F.data.startswith("pref:"), ~F.data == "pref:back")
async def edit_preferences_gender(query: CallbackQuery, state: FSMContext) -> None:
    """Изменить предпочтение по полу."""
    pref = query.data.split(":")[1]
    
    user_id = query.from_user.id
    db.update_profile(user_id, preferred_gender=pref)
    
    await query.answer()
    await query.message.answer(
        "Выбери предпочитаемый возраст:",
        reply_markup=get_age_range_keyboard()
    )


@router.message(ProfileEditState.editing_preferences)
async def edit_preferences_age(message: Message, state: FSMContext) -> None:
    """Изменить предпочтение по возрасту."""
    text = message.text
    age_ranges = {
        "18-25": (18, 25),
        "25-35": (25, 35),
        "35-50": (35, 50),
        "50+": (50, 99),
        "Любой возраст": (18, 99),
    }
    
    if text not in age_ranges:
        await message.answer("Выбери возраст из предложенных вариантов.")
        return
    
    min_age, max_age = age_ranges[text]
    
    user_id = message.from_user.id
    db.update_profile(user_id, preferred_age_min=min_age, preferred_age_max=max_age)
    
    await state.clear()
    await message.answer(
        "✅ Предпочтения обновлены!",
        reply_markup=get_main_menu_keyboard()
    )


@router.message(F.text == "⚙️ Настройки")
async def show_settings(message: Message, state: FSMContext) -> None:
    """Показать настройки."""
    user_id = message.from_user.id
    
    if not db.user_exists(user_id):
        await message.answer("Профиль не создан.")
        return
    
    await message.answer(
        "Настройки профиля:",
        reply_markup=get_settings_keyboard()
    )


@router.callback_query(F.data == "settings:delete")
async def delete_profile_confirm(query: CallbackQuery) -> None:
    """Подтвердить удаление профиля."""
    await query.answer()
    await query.message.answer(
        "⚠️ Ты уверен? Это действие нельзя отменить!",
        reply_markup=get_confirm_delete_keyboard()
    )


@router.callback_query(F.data == "delete:confirm")
async def delete_profile(query: CallbackQuery, state: FSMContext) -> None:
    """Удалить профиль."""
    user_id = query.from_user.id
    
    db.delete_profile(user_id)
    await state.clear()
    
    await query.answer()
    await query.message.answer(
        "❌ Профиль удален.\n\n"
        "Используй /start для создания нового профиля."
    )


@router.callback_query(F.data == "delete:cancel")
async def delete_profile_cancel(query: CallbackQuery) -> None:
    """Отмена удаления."""
    await query.answer()
    await query.message.answer(
        "Профиль сохранен.",
        reply_markup=get_main_menu_keyboard()
    )
