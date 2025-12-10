from typing import AsyncIterator
from app.domain.interfaces.comment import CommentRepositoryInterface
from app.domain.entities.comment import Comment


async def execute(repo: CommentRepositoryInterface, owner_id: int, post_id: int, offset: int = 0, limit: int = 100) -> AsyncIterator[Comment]:
	async for c in repo.list_by_post(owner_id=owner_id, post_id=post_id, offset=offset, limit=limit):
		yield c 