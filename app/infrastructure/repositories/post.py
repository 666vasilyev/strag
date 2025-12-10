from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import select
import logging
from app.domain.entities.post import Post
from app.domain.interfaces.post import PostRepositoryInterface
from app.infrastructure.db.orm.models import PostORM

logger = logging.getLogger(__name__)

class PostRepositorySQLAlchemy(PostRepositoryInterface):
    def __init__(self, session: Session):
        self.session = session

    def create(self, post: Post) -> Post:
        """Создание нового поста"""
        post_orm = PostORM(
            post_id=post.post_id,
            group_id=post.group_id,
            text=post.text,
            created_at=post.created_at,
            likes_count=post.likes_count,
            reposts_count=post.reposts_count,
            comments_count=post.comments_count,
            views_count=post.views_count
        )
        
        self.session.add(post_orm)
        self.session.flush()
        self.session.refresh(post_orm)
        self.session.commit()  # Явный коммит

        
        return Post(
            id=post_orm.id,
            post_id=post_orm.post_id,
            group_id=post_orm.group_id,
            text=post_orm.text,
            created_at=post_orm.created_at,
            likes_count=post_orm.likes_count,
            reposts_count=post_orm.reposts_count,
            comments_count=post_orm.comments_count,
            views_count=post_orm.views_count
        )

    def get_by_id(self, post_id: int) -> Optional[Post]:
        """Получение поста по post_id"""
        result = self.session.execute(
            select(PostORM).where(PostORM.post_id == post_id)
        )
        post_orm = result.scalars().first()
        
        if not post_orm:
            return None
            
        return Post(
            id=post_orm.id,
            post_id=post_orm.post_id,
            group_id=post_orm.group_id,
            text=post_orm.text,
            created_at=post_orm.created_at,
            likes_count=post_orm.likes_count,
            reposts_count=post_orm.reposts_count,
            comments_count=post_orm.comments_count,
            views_count=post_orm.views_count
        )

    def bulk_create(self, posts: List[Post]) -> List[Post]:
        """Массовое создание постов с обработкой дубликатов"""
        if not posts:
            return []
        
        created_posts = []
        
        for post in posts:
            try:
                # Проверяем, существует ли пост
                existing_post = self.get_by_id(post.post_id)
                if existing_post:
                    logger.debug(f"📋 Пост {post.post_id} уже существует, пропускаем")
                    continue
                
                # Создаем новый пост
                created_post = self.create(post)
                created_posts.append(created_post)
                
            except Exception as e:
                logger.warning(f"⚠️ Ошибка сохранения поста {post.post_id}: {e}")
                continue
        
        logger.info(f"💾 Сохранено {len(created_posts)} из {len(posts)} постов в БД")
        return created_posts

    def mark_as_sent(self, post_id: int) -> bool:
        """Отметить пост как отправленный (заглушка)"""
        return True