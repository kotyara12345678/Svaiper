"""
Клавиатуры для бота знакомств.
Содержит все инлайн и реплай клавиатуры для пользовательского интерфейса.
"""
from typing import Optional, List
from aiogram.types import (
    InlineKeyboardMarkup,
    InlineKeyboardButton,
    ReplyKeyboardMarkup,
    KeyboardButton,
)
from aiogram.utils.keyboard import InlineKeyboardBuilder, ReplyKeyboardBuilder


# ==================== REPLY KEYBOARDS ====================


def get_main_menu_keyboard() -> ReplyKeyboardMarkup:
    """Главное меню бота."""
    builder = ReplyKeyboardBuilder()
    builder.add(
        KeyboardButton(text="🔍 Искать анкеты"),
        KeyboardButton(text="👤 Мой профиль"),
        KeyboardButton(text="❤️ Мои лайки"),
        KeyboardButton(text="⚙️ Настройки"),
    )
    builder.adjust(2)
    return builder.as_markup(resize_keyboard=True)


def get_gender_reply_keyboard() -> ReplyKeyboardMarkup:
    """Клавиатура выбора пола (reply)."""
    builder = ReplyKeyboardBuilder()
    builder.add(
        KeyboardButton(text="👨 Мужской"),
        KeyboardButton(text="👩 Женский"),
    )
    builder.adjust(2)
    return builder.as_markup(resize_keyboard=True, one_time_keyboard=True)


def get_age_range_keyboard() -> ReplyKeyboardMarkup:
    """Клавиатура выбора возраста."""
    builder = ReplyKeyboardBuilder()
    builder.add(
        KeyboardButton(text="18-25"),
        KeyboardButton(text="25-35"),
        KeyboardButton(text="35-50"),
        KeyboardButton(text="50+"),
        KeyboardButton(text="Любой возраст"),
        KeyboardButton(text="🔙 Назад"),
    )
    builder.adjust(2)
    return builder.as_markup(resize_keyboard=True)


def get_skip_photos_keyboard() -> ReplyKeyboardMarkup:
    """Клавиатура пропуска фото."""
    builder = ReplyKeyboardBuilder()
    builder.add(KeyboardButton(text="⏭️ Пропустить"))
    return builder.as_markup(resize_keyboard=True, one_time_keyboard=True)


def get_profile_edit_keyboard() -> ReplyKeyboardMarkup:
    """Клавиатура редактирования профиля."""
    builder = ReplyKeyboardBuilder()
    builder.add(
        KeyboardButton(text="✏️ Изменить имя"),
        KeyboardButton(text="🔢 Изменить возраст"),
        KeyboardButton(text="📝 Изменить описание"),
        KeyboardButton(text="📸 Изменить фото"),
        KeyboardButton(text="⚙️ Предпочтения"),
        KeyboardButton(text="🔙 Назад"),
    )
    builder.adjust(2)
    return builder.as_markup(resize_keyboard=True)


def get_confirmation_keyboard() -> ReplyKeyboardMarkup:
    """Клавиатура подтверждения."""
    builder = ReplyKeyboardBuilder()
    builder.add(
        KeyboardButton(text="✅ Далее"),
        KeyboardButton(text="❌ Отмена"),
    )
    builder.adjust(2)
    return builder.as_markup(resize_keyboard=True, one_time_keyboard=True)


def get_cancel_keyboard() -> ReplyKeyboardMarkup:
    """Клавиатура отмены."""
    builder = ReplyKeyboardBuilder()
    builder.add(KeyboardButton(text="❌ Отмена"))
    return builder.as_markup(resize_keyboard=True, one_time_keyboard=True)


# ==================== INLINE KEYBOARDS ====================


def get_gender_inline_keyboard() -> InlineKeyboardMarkup:
    """Клавиатура выбора пола (inline)."""
    builder = InlineKeyboardBuilder()
    builder.add(
        InlineKeyboardButton(text="👨 Мужской", callback_data="gender:male"),
        InlineKeyboardButton(text="👩 Женский", callback_data="gender:female"),
    )
    return builder.as_markup()


def get_preferences_gender_keyboard() -> InlineKeyboardMarkup:
    """Клавиатура выбора предпочтений по полу."""
    builder = InlineKeyboardBuilder()
    builder.add(
        InlineKeyboardButton(text="👨 Мужчин", callback_data="pref:male"),
        InlineKeyboardButton(text="👩 Женщин", callback_data="pref:female"),
        InlineKeyboardButton(text="👥 Всех", callback_data="pref:any"),
    )
    builder.adjust(2)
    builder.row(InlineKeyboardButton(text="🔙 Назад", callback_data="pref:back"))
    return builder.as_markup()


def get_swipe_keyboard() -> InlineKeyboardMarkup:
    """Клавиатура для свайпа (лайк/дизлайк)."""
    builder = InlineKeyboardBuilder()
    builder.add(
        InlineKeyboardButton(text="👎 Дизлайк", callback_data="swipe:dislike"),
        InlineKeyboardButton(text="❤️ Лайк", callback_data="swipe:like"),
    )
    builder.adjust(2)
    return builder.as_markup()


def get_photo_keyboard() -> InlineKeyboardMarkup:
    """Клавиатура для загрузки фото."""
    builder = InlineKeyboardBuilder()
    builder.add(
        InlineKeyboardButton(text="Пропустить ➡️", callback_data="photo:skip"),
        InlineKeyboardButton(text="Готово ✅", callback_data="photo:done"),
    )
    builder.adjust(2)
    builder.row(InlineKeyboardButton(text="🔙 Назад", callback_data="photo:back"))
    return builder.as_markup()


def get_profile_actions_keyboard() -> InlineKeyboardMarkup:
    """Клавиатура действий с профилем."""
    builder = InlineKeyboardBuilder()
    builder.add(
        InlineKeyboardButton(text="✏️ Редактировать", callback_data="profile:edit"),
        InlineKeyboardButton(text="🔄 Обновить фото", callback_data="profile:photos"),
        InlineKeyboardButton(text="🔙 В меню", callback_data="menu:back"),
    )
    builder.adjust(2)
    return builder.as_markup()


def get_likes_keyboard(likes: List[tuple[int, str]]) -> InlineKeyboardMarkup:
    """
    Клавиатура списка лайков.
    
    Args:
        likes: Список кортежей (user_id, user_name)
    """
    builder = InlineKeyboardBuilder()
    for user_id, name in likes:
        builder.add(
            InlineKeyboardButton(
                text=f"💕 {name}",
                callback_data=f"like:view_{user_id}",
            )
        )
    builder.add(
        InlineKeyboardButton(text="🔙 В меню", callback_data="menu:back")
    )
    return builder.as_markup()


def get_like_detail_keyboard(user_id: int) -> InlineKeyboardMarkup:
    """Клавиатура для деталей лайка."""
    builder = InlineKeyboardBuilder()
    builder.add(
        InlineKeyboardButton(text="💬 Открыть чат", callback_data=f"chat:open_{user_id}"),
        InlineKeyboardButton(text="🔙 Назад к лайкам", callback_data="likes:back"),
    )
    builder.adjust(1)
    return builder.as_markup()


def get_chat_back_keyboard() -> InlineKeyboardMarkup:
    """Клавиатура возврата из чата."""
    builder = InlineKeyboardBuilder()
    builder.add(
        InlineKeyboardButton(text="🔙 К лайкам", callback_data="chats:back"),
    )
    return builder.as_markup()


def get_settings_keyboard() -> InlineKeyboardMarkup:
    """Клавиатура настроек."""
    builder = InlineKeyboardBuilder()
    builder.add(
        InlineKeyboardButton(text="⚙️ Редактировать профиль", callback_data="settings:profile"),
        InlineKeyboardButton(text="🔍 Предпочтения поиска", callback_data="settings:preferences"),
        InlineKeyboardButton(text="🗑️ Удалить профиль", callback_data="settings:delete"),
        InlineKeyboardButton(text="🔙 В меню", callback_data="menu:back"),
    )
    builder.adjust(1)
    return builder.as_markup()


def get_confirm_delete_keyboard() -> InlineKeyboardMarkup:
    """Клавиатура подтверждения удаления."""
    builder = InlineKeyboardBuilder()
    builder.add(
        InlineKeyboardButton(text="✅ Да, удалить", callback_data="delete:confirm"),
        InlineKeyboardButton(text="❌ Отмена", callback_data="delete:cancel"),
    )
    builder.adjust(2)
    return builder.as_markup()


def get_back_to_menu() -> InlineKeyboardMarkup:
    """Клавиатура возврата в главное меню."""
    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(text="🔙 В меню", callback_data="menu:back"))
    return builder.as_markup()