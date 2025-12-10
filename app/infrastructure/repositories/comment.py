import logging

from sqlalchemy.orm import Session
from sqlalchemy import select
from typing import Optional, Iterator, List

from app.domain.entities.comment import Comment
from app.domain.interfaces.comment import CommentRepositoryInterface
from app.infrastructure.db.orm.models import CommentORM

logger = logging.getLogger(__name__)


class CommentRepositorySQLAlchemy(CommentRepositoryInterface):
	def __init__(self, session: Session) -> None:
		self.session = session

	def get(self, comment_id: int) -> Optional[Comment]:
		row = self.session.get(CommentORM, comment_id)
		if not row:
			return None
		return Comment(
			id=row.id,
			post_id=row.post_id,
			owner_id=row.owner_id,
			text=row.text,
			created_at=row.created_at,
			author_id=row.author_id,
		)

	def create(self, comment: Comment) -> Comment:
		comment_orm = CommentORM(
			post_id=comment.post_id,
			owner_id=comment.owner_id,
			text=comment.text,
			created_at=comment.created_at,
			author_id=comment.author_id,
		)
		self.session.add(comment_orm)
		self.session.commit()
		return comment

	def list(self, owner_id: int, post_id: int) -> Iterator[Comment]:
		stmt = select(CommentORM).where(
			CommentORM.owner_id == owner_id,
			CommentORM.post_id == post_id
		)
		result = self.session.execute(stmt)
		for row in result.scalars():
			yield Comment(
				id=row.id,
				post_id=row.post_id,
				owner_id=row.owner_id,
				text=row.text,
				created_at=row.created_at,
				author_id=row.author_id,
			)

	def bulk_create(self, comments: List[Comment]) -> List[Comment]:
		"""Создает несколько комментариев за один запрос."""
		logger.info(f"Начинаем batch-создание {len(comments)} комментариев")
		
		comment_orms = []
		for i, comment in enumerate(comments):
			logger.debug(f"Обрабатываем комментарий {i+1}/{len(comments)}: ID={comment.id}, текст='{comment.text[:50]}...'")
			comment_orm = CommentORM(
				post_id=comment.post_id,
				owner_id=comment.owner_id,
				text=comment.text,
				created_at=comment.created_at,
				author_id=comment.author_id,
			)
			comment_orms.append(comment_orm)
		
		logger.info(f"Добавляем {len(comment_orms)} комментариев в сессию")
		self.session.add_all(comment_orms)
		
		logger.info("Коммитим транзакцию...")
		self.session.commit()
		logger.info("Транзакция закоммичена")
		
		# Возвращаем созданные комментарии с обновленными ID
		created_comments = []
		for i, comment_orm in enumerate(comment_orms):
			comment = comments[i]
			comment.id = comment_orm.id
			created_comments.append(comment)
			logger.debug(f"Создан комментарий с ID: {comment_orm.id}")
		
		logger.info(f"Итого создано комментариев: {len(created_comments)}")
		return created_comments