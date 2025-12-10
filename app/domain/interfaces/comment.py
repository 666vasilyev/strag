from abc import ABC, abstractmethod
from typing import Iterator, Optional, List
from app.domain.entities.comment import Comment


class CommentRepositoryInterface(ABC):
    @abstractmethod
    def get(self, comment_id: int) -> Optional[Comment]:
        ...

    @abstractmethod
    def list(self, owner_id: int, post_id: int) -> Iterator[Comment]:
        ...

    @abstractmethod
    def create(self, comment: Comment) -> Comment:
        ...

    @abstractmethod
    def bulk_create(self, comments: List[Comment]) -> List[Comment]:
        ...