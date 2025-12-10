from dataclasses import dataclass
from datetime import datetime
from typing import Optional, Dict, Any


@dataclass(slots=True)
class Comment:
    id: int
    post_id: int
    owner_id: int
    text: str
    created_at: datetime
    author_id: Optional[int] = None
    parent_comment_id: Optional[int] = None
    is_reply: bool = False
    likes_count: Optional[int] = None
    raw_data: Optional[Dict[str, Any]] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Преобразует доменную сущность комментария в словарь."""
        return {
            "id": self.id,
            "post_id": self.post_id,
            "owner_id": self.owner_id,
            "text": self.text,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "author_id": self.author_id,
            "parent_comment_id": self.parent_comment_id,
            "is_reply": self.is_reply,
            "likes_count": self.likes_count,
            "raw_data": self.raw_data,
        }

