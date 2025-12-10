from typing import Optional
from app.domain.interfaces.post import PostRepositoryInterface
from app.domain.entities.post import Post


def execute(repo: PostRepositoryInterface, post_id: int) -> Optional[Post]:
	return repo.get_by_id(post_id)