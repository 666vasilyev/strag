from datetime import datetime

from app.domain.entities.comment import Comment
from app.application.dtos.comment import CommentDTO


class CommentConverter:
    """Конвертер для преобразования VK комментариев в доменные сущности."""
    
    @staticmethod
    def to_domain_entity(vk_comment: CommentDTO) -> Comment:
        """Преобразует VK комментарий в доменную сущность.
        
        Args:
            vk_comment: DTO комментария из VK API
            
        Returns:
            Comment: Доменная сущность комментария
        """
        return Comment(
            id=vk_comment.id,
            post_id=vk_comment.post_id,
            owner_id=vk_comment.owner_id,
            text=vk_comment.text,
            created_at=datetime.fromtimestamp(vk_comment.date),
            author_id=vk_comment.from_id,
        )