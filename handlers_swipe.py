"""
Handlers для просмотра и свайпинга анкет.
"""
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram import Bot

from keyboards import get_swipe_keyboard, get_main_menu_keyboard
from states import SwipeState
from database import db

router = Router()


@router.message(F.text == "🔍 Искать анкеты")
async def start_browsing(message: Message, state: FSMContext) -> None:
    """Начать просмотр анкет."""
    user_id = message.from_user.id
    
    # Проверить, зарегистрирован ли пользователь
    if not db.user_exists(user_id):
        await message.answer(
            "Сначала создай профиль. Используй /start"
        )
        return
    
    await state.set_state(SwipeState.browsing)
    await show_next_profile(message.from_user.id, message, state)


async def show_next_profile(user_id: int, message: Message, state: FSMContext) -> None:
    """Показать следующую анкету."""
    candidates = db.get_candidates(user_id)
    
    if not candidates:
        await message.answer(
            "😔 Нет новых анкет. Попробуй позже!\n\n"
            "Выбери что-нибудь еще:",
            reply_markup=get_main_menu_keyboard()
        )
        await state.clear()
        return
    
    # Взять первого кандидата
    candidate_id = candidates[0]
    profile = db.get_profile(candidate_id)
    
    if not profile:
        # Если профиль не найден, пропустить
        await message.answer("Ошибка при загрузке анкеты. Попробуем дальше...")
        await show_next_profile(user_id, message, state)
        return
    
    # Сохранить текущего кандидата в состояние
    await state.update_data(current_candidate_id=candidate_id)
    
    # Построить текст профиля
    profile_text = f"""
👤 <b>{profile['name']}</b>, {profile['age']}

📝 {profile['description']}

❤️ Ищет: {get_gender_display(profile['preferred_gender'])}, {profile['preferred_age_min']}-{profile['preferred_age_max']} лет
"""
    
    # Показать фото и профиль
    if profile.get("photos"):
        # Показать первое фото с описанием
        await message.answer_photo(
            photo=profile["photos"][0],
            caption=profile_text,
            parse_mode="HTML",
            reply_markup=get_swipe_keyboard()
        )
    else:
        await message.answer(
            profile_text,
            parse_mode="HTML",
            reply_markup=get_swipe_keyboard()
        )


def get_gender_display(gender: str) -> str:
    """Получить отображение пола."""
    gender_map = {
        "male": "👨 Мужчин",
        "female": "👩 Женщин",
        "any": "👥 Любых",
    }
    return gender_map.get(gender, "👥 Любых")


@router.callback_query(SwipeState.browsing, F.data == "swipe:like")
async def swipe_like(query: CallbackQuery, state: FSMContext, bot: Bot) -> None:
    """Поставить лайк."""
    user_id = query.from_user.id
    
    data = await state.get_data()
    candidate_id = data.get("current_candidate_id")
    
    if not candidate_id:
        await query.answer("Ошибка. Попробуй еще раз.", show_alert=True)
        return
    
    # Добавить лайк
    db.add_like(user_id, candidate_id)
    
    # Проверить, есть ли взаимный лайк
    if db._match_exists(user_id, candidate_id):
        # Взаимный лайк! Отправить уведомление обоим
        your_profile = db.get_profile(user_id)
        like_profile = db.get_profile(candidate_id)
        
        # Уведомление текущему пользователю
        await query.answer("💕 Лайк найден!", show_alert=True)
        
        like_text = f"💕 <b>{like_profile['name']}</b> вам тоже понравился!\n\n✨ <b>@{like_profile.get('username', 'unknown')}</b>"
        
        try:
            await query.message.answer(
                like_text,
                parse_mode="HTML",
                reply_markup=get_main_menu_keyboard()
            )
        except:
            pass
        
        # Отправить уведомление другому пользователю
        notification_text = f"💕 <b>{your_profile['name']}</b> вам понравился!\n\n✨ <b>@{your_profile.get('username', 'unknown')}</b>"
        
        try:
            await bot.send_message(
                chat_id=candidate_id,
                text=notification_text,
                parse_mode="HTML"
            )
        except:
            pass
    else:
        # Обычный лайк - отправить уведомление
        your_profile = db.get_profile(user_id)
        
        notification_text = f"❤️ <b>{your_profile['name']}</b> вам понравился!\n\n✨ <b>@{your_profile.get('username', 'unknown')}</b>"
        
        try:
            await bot.send_message(
                chat_id=candidate_id,
                text=notification_text,
                parse_mode="HTML"
            )
        except:
            pass
        
        await query.answer("❤️ Лайк добавлен!")
    
    # Показать следующую анкету
    await state.update_data(current_candidate_id=None)
    await show_next_profile(user_id, query.message, state)


@router.callback_query(SwipeState.browsing, F.data == "swipe:dislike")
async def swipe_dislike(query: CallbackQuery, state: FSMContext) -> None:
    """Поставить дизлайк (пропустить)."""
    from datetime import datetime
    
    user_id = query.from_user.id
    
    data = await state.get_data()
    candidate_id = data.get("current_candidate_id")
    
    if candidate_id:
        # Добавить как просмотренную анкету (без лайка)
        db.likes.append({
            "from_user_id": user_id,
            "to_user_id": candidate_id,
            "timestamp": datetime.now().isoformat()
        })
        db._save()
    
    await query.answer("👎 Пропущено")
    
    # Показать следующую анкету
    await state.update_data(current_candidate_id=None)
    await show_next_profile(user_id, query.message, state)


@router.callback_query(SwipeState.browsing, F.data == "swipe:back")
async def browsing_back(query: CallbackQuery, state: FSMContext) -> None:
    """Вернуться в меню из режима просмотра."""
    await state.clear()
    await query.answer()
    await query.message.answer(
        "Вернемся в меню.",
        reply_markup=get_main_menu_keyboard()
    )
