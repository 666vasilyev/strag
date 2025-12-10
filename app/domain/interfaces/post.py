from abc import ABC, abstractmethod
from typing import List, Optional
from app.domain.entities.post import Post


class PostRepositoryInterface(ABC):
    @abstractmethod
    def create(self, post: Post) -> Post:
        """Создание нового поста"""
        ...

    @abstractmethod
    def get_by_id(self, post_id: int) -> Optional[Post]:
        """Получение поста по post_id"""
        ...

    @abstractmethod
    def bulk_create(self, posts: List[Post]) -> List[Post]:
        """Массовое создание постов с обработкой дубликатов"""
        ...

    @abstractmethod
    def mark_as_sent(self, post_id: int) -> bool:
        """Отметить пост как отправленный"""
        ...