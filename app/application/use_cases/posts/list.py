from typing import Iterator
from app.domain.interfaces.post import PostRepositoryInterface
from app.domain.entities.post import Post


def execute(repo: PostRepositoryInterface, group_id: int) -> Iterator[Post]:
	return repo.list(group_id)