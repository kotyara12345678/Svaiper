"""
Handlers для просмотра лайков.
Чаты удалены - общение происходит прямо в Telegram между пользователями.
"""
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext

from keyboards import (
    get_main_menu_keyboard,
    get_likes_keyboard,
    get_like_detail_keyboard,
)
from database import db

router = Router()


@router.message(F.text == "❤️ Мои лайки")
async def show_likes(message: Message, state: FSMContext) -> None:
    """Показать список лайков."""
    user_id = message.from_user.id
    
    if not db.user_exists(user_id):
        await message.answer("Профиль не создан.")
        return
    
    likes = db.get_user_matches(user_id)
    
    if not likes:
        await message.answer(
            "💔 У тебя еще нет лайков. Начни свайпить!",
            reply_markup=get_main_menu_keyboard()
        )
        return
    
    # Получить информацию о лайках
    likes_info = []
    for like_id in likes:
        profile = db.get_profile(like_id)
        if profile:
            likes_info.append((like_id, profile["name"]))
    
    if not likes_info:
        await message.answer(
            "⚠️ Ошибка при загрузке лайков.",
            reply_markup=get_main_menu_keyboard()
        )
        return
    
    await message.answer(
        f"💕 Твои лайки ({len(likes_info)}):",
        reply_markup=get_likes_keyboard(likes_info)
    )


@router.callback_query(F.data.startswith("like:view_"))
async def view_like(query: CallbackQuery) -> None:
    """Показать деталь лайка."""
    like_user_id = int(query.data.split("_")[1])
    
    profile = db.get_profile(like_user_id)
    if not profile:
        await query.answer("Профиль не найден.", show_alert=True)
        return
    
    profile_text = f"""
<b>{profile['name']}</b>, {profile['age']}

📝 {profile['description']}

❤️ Ищет: {'👨 Мужчин' if profile['preferred_gender'] == 'male' else '👩 Женщин' if profile['preferred_gender'] == 'female' else '👥 Любых'}
Возраст: {profile['preferred_age_min']}-{profile['preferred_age_max']} лет

✨ <b>@{profile.get('username', 'unknown')}</b>
"""
    
    await query.answer()
    
    if profile.get("photos"):
        await query.message.answer_photo(
            photo=profile["photos"][0],
            caption=profile_text,
            parse_mode="HTML",
            reply_markup=get_like_detail_keyboard(like_user_id)
        )
    else:
        await query.message.answer(
            profile_text,
            parse_mode="HTML",
            reply_markup=get_like_detail_keyboard(like_user_id)
        )


@router.callback_query(F.data == "likes:back")
async def likes_back(query: CallbackQuery) -> None:
    """Вернуться в меню из лайков."""
    await query.answer()
    await query.message.answer(
        "🔙 Вернемся в меню.",
        reply_markup=get_main_menu_keyboard()
    )
