"""
Хранилище данных бота знакомств.
Использует JSON-файл для простоты (MVP).
"""
import json
import os
from dataclasses import dataclass, field, asdict
from datetime import datetime
from typing import Optional, List, Dict, Any
from config import config


@dataclass
class Photo:
    """Фотография в анкете."""
    file_id: str  # Telegram file_id


@dataclass
class Profile:
    """Анкета пользователя."""
    user_id: int
    name: str
    age: int
    gender: str  # "male" или "female"
    description: str
    photos: List[str] = field(default_factory=list)  # list of file_ids
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    
    # Предпочтения
    preferred_gender: str = "any"  # "male", "female", "any"
    preferred_age_min: int = 18
    preferred_age_max: int = 99
    
    # Контакт
    username: str = "unknown"  # Telegram username


@dataclass
class Like:
    """Лайк от пользователя."""
    from_user_id: int
    to_user_id: int
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())


@dataclass
class Match:
    """Взаимный лайк (матч)."""
    user_id_1: int
    user_id_2: int
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())


@dataclass
class Message:
    """Сообщение в чате."""
    from_user_id: int
    to_user_id: int
    text: str
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())


class Database:
    """Простое JSON-хранилище."""
    
    def __init__(self, path: str = config.DATABASE_PATH):
        self.path = path
        self.data = self._load()
    
    def _load(self) -> dict:
        """Загрузка данных из файла."""
        if os.path.exists(self.path):
            try:
                with open(self.path, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError):
                pass
        return self._empty_db()
    
    def _empty_db(self) -> dict:
        """Пустая структура БД."""
        return {
            "profiles": {},      # user_id -> Profile
            "likes": [],         # List[Like]
            "matches": [],       # List[Match]
            "messages": [],      # List[Message]
            "states": {}         # user_id -> state (для FSM)
        }
    
    def _save(self):
        """Сохранение данных в файл."""
        with open(self.path, 'w', encoding='utf-8') as f:
            json.dump(self.data, f, ensure_ascii=False, indent=2)
    
    # === Профили ===
    
    def get_profile(self, user_id: int) -> Optional[dict]:
        """Получить анкету пользователя."""
        return self.data["profiles"].get(str(user_id))
    
    def user_exists(self, user_id: int) -> bool:
        """Проверить, существует ли профиль пользователя."""
        return str(user_id) in self.data["profiles"]
    
    def save_profile(self, profile: Profile):
        """Сохранить/обновить анкету."""
        self.data["profiles"][str(profile.user_id)] = asdict(profile)
        self._save()
    
    def create_profile(self, user_id: int, name: str, age: int, gender: str, description: str, 
                      photos: Optional[List[str]] = None, preferred_gender: str = "any",
                      preferred_age_min: int = 18, preferred_age_max: int = 99, username: str = None) -> bool:
        """Создать новый профиль."""
        if self.user_exists(user_id):
            return False
        
        profile = Profile(
            user_id=user_id,
            name=name,
            age=age,
            gender=gender,
            description=description,
            photos=photos or [],
            preferred_gender=preferred_gender,
            preferred_age_min=preferred_age_min,
            preferred_age_max=preferred_age_max,
            username=username or "unknown",
        )
        self.data["profiles"][str(user_id)] = asdict(profile)
        self._save()
        return True
    
    def update_profile(self, user_id: int, **kwargs) -> bool:
        """Обновить профиль пользователя."""
        if not self.user_exists(user_id):
            return False
        
        self.data["profiles"][str(user_id)].update(kwargs)
        self._save()
        return True
    
    def add_photo(self, user_id: int, file_id: str) -> bool:
        """Добавить фото в профиль."""
        profile = self.get_profile(user_id)
        if not profile:
            return False
        
        photos = profile.get("photos", [])
        if len(photos) >= config.MAX_PHOTOS:
            return False
        
        photos.append(file_id)
        profile["photos"] = photos
        self._save()
        return True
    
    def clear_photos(self, user_id: int) -> bool:
        """Очистить все фото."""
        profile = self.get_profile(user_id)
        if not profile:
            return False
        
        profile["photos"] = []
        self._save()
        return True
    
    def get_all_profiles(self) -> list:
        """Получить все анкеты."""
        return list(self.data["profiles"].values())
    
    # === Лайки ===
    
    def add_like(self, from_user_id: int, to_user_id: int) -> bool:
        """Добавить лайк."""
        # Проверить, уже ли есть лайк
        if self.is_liked(from_user_id, to_user_id):
            return False
        
        like = Like(from_user_id=from_user_id, to_user_id=to_user_id)
        self.data["likes"].append(asdict(like))
        
        # Проверить взаимный лайк и создать матч
        if self.check_mutual_like(from_user_id, to_user_id):
            match = Match(user_id_1=from_user_id, user_id_2=to_user_id)
            self.data["matches"].append(asdict(match))
        
        self._save()
        return True
    
    def is_liked(self, from_user_id: int, to_user_id: int) -> bool:
        """Проверить, есть ли лайк."""
        for like in self.data["likes"]:
            if like["from_user_id"] == from_user_id and like["to_user_id"] == to_user_id:
                return True
        return False
    
    def has_liked(self, from_user_id: int, to_user_id: int) -> bool:
        """Проверить, поставил ли пользователь лайк."""
        return self.is_liked(from_user_id, to_user_id)
    
    def get_viewed_profiles(self, user_id: int) -> List[int]:
        """Получить список просмотренных профилей (лайк)."""
        viewed = []
        for like in self.data["likes"]:
            if like["from_user_id"] == user_id:
                viewed.append(like["to_user_id"])
        return viewed
    
    def get_candidates(self, user_id: int, limit: int = 10) -> List[int]:
        """Получить список кандидатов для свайпинга."""
        user_profile = self.get_profile(user_id)
        if not user_profile:
            return []
        
        viewed_profiles = self.get_viewed_profiles(user_id)
        candidates = []
        
        for profile_id_str, profile in self.data["profiles"].items():
            profile_id = int(profile_id_str)
            
            # Исключить самого себя и уже просмотренные
            if profile_id == user_id or profile_id in viewed_profiles:
                continue
            
            # Проверить предпочтения
            if not self._matches_preferences(user_profile, profile):
                continue
            
            candidates.append(profile_id)
        
        return candidates[:limit]
    
    def _matches_preferences(self, user_profile: dict, candidate_profile: dict) -> bool:
        """Проверить, соответствует ли кандидат предпочтениям пользователя."""
        # Проверить пол
        if user_profile.get("preferred_gender") != "any":
            if user_profile.get("preferred_gender") != candidate_profile.get("gender"):
                return False
        
        # Проверить возраст
        candidate_age = candidate_profile.get("age", 0)
        user_min_age = user_profile.get("preferred_age_min", 18)
        user_max_age = user_profile.get("preferred_age_max", 99)
        if not (user_min_age <= candidate_age <= user_max_age):
            return False
        
        # Также проверить обратные предпочтения
        if candidate_profile.get("preferred_gender") != "any":
            if candidate_profile.get("preferred_gender") != user_profile.get("gender"):
                return False
        
        candidate_min_age = candidate_profile.get("preferred_age_min", 18)
        candidate_max_age = candidate_profile.get("preferred_age_max", 99)
        user_age = user_profile.get("age", 0)
        if not (candidate_min_age <= user_age <= candidate_max_age):
            return False
        
        return True
    
    def check_mutual_like(self, user1_id: int, user2_id: int) -> bool:
        """Проверить взаимный лайк."""
        return self.is_liked(user1_id, user2_id) and self.is_liked(user2_id, user1_id)
    
    # === Матчи ===
    
    def add_match(self, match: Match):
        """Добавить матч."""
        self.data["matches"].append(asdict(match))
        self._save()
    
    def get_user_matches(self, user_id: int) -> List[int]:
        """Получить список матчей пользователя."""
        matches = []
        for match in self.data["matches"]:
            if match["user_id_1"] == user_id:
                matches.append(match["user_id_2"])
            elif match["user_id_2"] == user_id:
                matches.append(match["user_id_1"])
        return matches
    
    def get_matches(self, user_id: int) -> list:
        """Получить все матчи пользователя."""
        matches = []
        for match in self.data["matches"]:
            if match["user_id_1"] == user_id or match["user_id_2"] == user_id:
                # Находим ID другого пользователя
                other_id = match["user_id_2"] if match["user_id_1"] == user_id else match["user_id_1"]
                matches.append({
                    "other_user_id": other_id,
                    "created_at": match["created_at"]
                })
        return matches
    
    def get_match_count(self, user_id: int) -> int:
        """Получить количество матчей."""
        return len(self.get_user_matches(user_id))
    
    # === Сообщения ===
    
    def add_message(self, from_user_id: int, to_user_id: int, text: str) -> bool:
        """Добавить сообщение."""
        # Проверить, есть ли матч между пользователями
        if not self._match_exists(from_user_id, to_user_id):
            return False
        
        message = Message(from_user_id=from_user_id, to_user_id=to_user_id, text=text)
        self.data["messages"].append(asdict(message))
        self._save()
        return True
    
    def get_messages(self, user1_id: int, user2_id: int) -> list:
        """Получить историю сообщений между пользователями."""
        messages = []
        for msg in self.data["messages"]:
            if (msg["from_user_id"] == user1_id and msg["to_user_id"] == user2_id) or \
               (msg["from_user_id"] == user2_id and msg["to_user_id"] == user1_id):
                messages.append(msg)
        return sorted(messages, key=lambda x: x["timestamp"])
    
    def get_chat_messages(self, user_id_1: int, user_id_2: int, limit: int = 50) -> list:
        """Получить сообщения между двумя пользователями (последние limit)."""
        messages = self.get_messages(user_id_1, user_id_2)
        return messages[-limit:]
    
    def get_user_chats(self, user_id: int) -> List[int]:
        """Получить список активных чатов (матчи, в которых есть сообщения)."""
        chat_users = set()
        for msg in self.data["messages"]:
            if msg["from_user_id"] == user_id:
                chat_users.add(msg["to_user_id"])
            elif msg["to_user_id"] == user_id:
                chat_users.add(msg["from_user_id"])
        return list(chat_users)
    
    def _match_exists(self, user_id_1: int, user_id_2: int) -> bool:
        """Проверить, существует ли матч."""
        return any(
            (m["user_id_1"] == user_id_1 and m["user_id_2"] == user_id_2)
            or (m["user_id_1"] == user_id_2 and m["user_id_2"] == user_id_1)
            for m in self.data["matches"]
        )
    
    # === Состояние (FSM) ===
    
    def get_state(self, user_id: int) -> Optional[str]:
        """Получить состояние пользователя."""
        return self.data["states"].get(str(user_id))
    
    def set_state(self, user_id: int, state: str):
        """Установить состояние пользователя."""
        self.data["states"][str(user_id)] = state
        self._save()
    
    def clear_state(self, user_id: int):
        """Очистить состояние пользователя."""
        if str(user_id) in self.data["states"]:
            del self.data["states"][str(user_id)]
            self._save()
    
    def get_all_users_count(self) -> int:
        """Получить количество пользователей."""
        return len(self.data["profiles"])
    
    def get_all_users(self) -> List[int]:
        """Получить список всех user_id."""
        return [int(uid) for uid in self.data["profiles"].keys()]
    
    def delete_profile(self, user_id: int) -> bool:
        """Удалить профиль пользователя."""
        if not self.user_exists(user_id):
            return False
        
        user_id_str = str(user_id)
        del self.data["profiles"][user_id_str]
        
        # Удалить связанные лайки, матчи и сообщения
        self.data["likes"] = [l for l in self.data["likes"] 
                             if l["from_user_id"] != user_id and l["to_user_id"] != user_id]
        self.data["matches"] = [m for m in self.data["matches"] 
                               if m["user_id_1"] != user_id and m["user_id_2"] != user_id]
        self.data["messages"] = [msg for msg in self.data["messages"] 
                                if msg["from_user_id"] != user_id and msg["to_user_id"] != user_id]
        
        self._save()
        return True


# Глобальный экземпляр БД
db = Database()