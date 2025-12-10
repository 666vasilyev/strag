from dataclasses import dataclass
from datetime import datetime
from typing import Optional, Dict, Any


@dataclass
class Post:
    id: Optional[int] = None  # ID в базе данных (auto-increment)
    post_id: int = 0  # ID поста в VK
    group_id: int = 0  # ID группы
    text: str = ""
    created_at: datetime = None
    likes_count: int = 0
    reposts_count: int = 0
    comments_count: int = 0
    views_count: int = 0

    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.now()

    @property
    def url(self) -> str:
        return f"https://vk.com/wall-{self.group_id}_{self.post_id}"
    
    def to_dict(self) -> Dict[str, Any]:
        """Преобразует доменную сущность поста в словарь."""
        return {
            "id": self.id,
            "owner_id": self.group_id, # Assuming owner_id is group_id for now
            "text": self.text,
            "created_at": self.created_at.isoformat(),
            "likes_count": self.likes_count,
            "reposts_count": self.reposts_count,
            "comments_count": self.comments_count,
            "views_count": self.views_count,
        } 