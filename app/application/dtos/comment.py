from dataclasses import dataclass
from typing import Optional


@dataclass
class CommentDTO:
    """DTO для комментария из VK API."""
    id: int
    post_id: int
    owner_id: int
    text: str
    date: int
    from_id: Optional[int] = None
