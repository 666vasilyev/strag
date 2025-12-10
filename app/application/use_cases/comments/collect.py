from typing import List, Dict, Any, Optional
from app.infrastructure.clients.vk_client import VKClient


async def collect_comments_from_vk(
	vk_client: VKClient,
	owner_id: int,
	post_id: int,
	sort: str = "asc",
	include_likes: bool = False,
	thread_items_count: int = 10,
	start_comment_id: Optional[int] = None,
) -> List[Dict[str, Any]]:
	"""Собирает комментарии из VK для указанного поста.
	
	Args:
		vk_client: Клиент VK API
		owner_id: ID владельца стены (положительный для пользователя, отрицательный для сообщества)
		post_id: ID поста на стене
		sort: порядок сортировки ('asc' или 'desc')
		include_likes: включать ли информацию о лайках
		thread_items_count: количество ответов для предпросмотра в каждом комментарии
		start_comment_id: ID комментария, с которого начинать сбор
		
	Returns:
		Список комментариев в формате VK API с дополнительными полями is_reply и parent_comment_id
	"""
	comments = []
	for comment in vk_client.get_comments(
		owner_id=owner_id,
		post_id=post_id,
		sort=sort,
		include_likes=include_likes,
		thread_items_count=thread_items_count,
		start_comment_id=start_comment_id,
	):
		comments.append(comment)
	
	return comments