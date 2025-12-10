from typing import List, Optional
from datetime import datetime
import logging

from app.domain.entities.comment import Comment
from app.domain.entities.post import Post
from app.domain.interfaces.comment import CommentRepositoryInterface
from app.domain.interfaces.post import PostRepositoryInterface
from app.domain.interfaces.account import AccountRepositoryInterface
from app.infrastructure.clients.vk_client import VKClient
from app.application.dtos.comment import CommentDTO
from app.application.services.comment_converter import CommentConverter
from app.application.use_cases.vk_accounts.get_least_used import get_least_used_vk_account

logger = logging.getLogger(__name__)


async def sync_comments_from_vk(
	comment_repo: CommentRepositoryInterface,
	post_repo: PostRepositoryInterface,
	account_repo: AccountRepositoryInterface,
	owner_id: int,
	post_id: int,
	sort: str = "asc",
	include_likes: bool = False,
	thread_items_count: int = 10,
	start_comment_id: Optional[int] = None,
) -> List[Comment]:
	"""Синхронизирует комментарии из VK с базой данных.
	
	Args:
		comment_repo: Репозиторий комментариев
		post_repo: Репозиторий постов
		account_repo: Репозиторий VK аккаунтов
		owner_id: ID владельца стены
		post_id: ID поста
		sort: Порядок сортировки
		include_likes: Включать ли информацию о лайках
		thread_items_count: Количество комментариев в ветке
		start_comment_id: ID комментария для начала выборки
		
	Returns:
		List[Comment]: Список синхронизированных комментариев
	"""
	logger.info(f"Начинаем синхронизацию комментариев для поста {post_id}")
	
	# Выбираем VK аккаунт с наименьшим количеством потраченных токенов
	try:
		account = await get_least_used_vk_account(account_repo)
		logger.info(f"Выбран VK аккаунт: {account.login} (ID: {account.id})")
	except ValueError as e:
		logger.error(f"Ошибка выбора VK аккаунта: {e}")
		raise ValueError("Нет доступных VK аккаунтов для синхронизации")
	
	# Создаем VK клиент с выбранным аккаунтом
	vk_client = VKClient(access_token=account.access_token)
	
	# Проверяем доступность VK API
	if not vk_client.ping():
		logger.error("VK API недоступен")
		raise ValueError("VK API недоступен")
	
	# Увеличиваем счетчик потраченных токенов для аккаунта
	account_repo.increment_api_tokens(account.id, tokens=1)

	
	logger.info(f"Увеличен счетчик токенов для аккаунта {account.login}")
	
	# Проверяем, существует ли пост в базе данных
	existing_post = post_repo.get_by_id(post_id)
	if not existing_post:
		logger.info("Пост не найден в БД, создаем его")
		# Если поста нет, создаем его
		post_data = vk_client.get_post(owner_id, post_id)
		if not post_data:
			raise ValueError(f"Пост {post_id} не найден в VK")
		
		post = Post(
			post_id=post_data.get("id"),
			group_id=owner_id,
			text=post_data.get("text", ""),
			created_at=datetime.fromtimestamp(post_data["date"]),
			likes_count=post_data.get("likes", {}).get("count", 0),
			reposts_count=post_data.get("reposts", {}).get("count", 0),
			comments_count=post_data.get("comments", {}).get("count", 0),
			views_count=post_data.get("views", {}).get("count", 0),
		)
		post_repo.create(post)
		logger.info(f"Пост создан: {post.post_id}")
	else:
		logger.info(f"Пост уже существует в БД: {existing_post.post_id}")
	
	# Получаем все комментарии из VK
	logger.info("Получаем комментарии из VK API...")
	all_vk_comments = []
	
	for vk_comment_data in vk_client.get_comments(
		owner_id=owner_id,
		post_id=post_id,
		sort=sort,
		include_likes=include_likes,
		thread_items_count=thread_items_count,
		start_comment_id=start_comment_id,
	):
		all_vk_comments.append(vk_comment_data)
		logger.debug(f"Получен комментарий: ID={vk_comment_data['id']}, текст='{vk_comment_data.get('text', '')[:50]}...'")
	
	logger.info(f"Всего получено комментариев: {len(all_vk_comments)}")
	
	# Конвертируем все комментарии в доменные сущности
	domain_comments = []
	for vk_comment_data in all_vk_comments:
		# Конвертируем в DTO
		vk_comment_dto = CommentDTO(
			id=vk_comment_data["id"],
			post_id=post_id,
			owner_id=owner_id,
			text=vk_comment_data.get("text", ""),
			date=vk_comment_data["date"],
			from_id=vk_comment_data.get("from_id"),
		)
		
		# Конвертируем в доменную сущность
		comment = CommentConverter.to_domain_entity(vk_comment_dto)
		domain_comments.append(comment)
	
	logger.info(f"Подготовлено к сохранению: {len(domain_comments)}")
	
	# Сохраняем все комментарии batch-операцией
	if domain_comments:
		logger.info("Сохраняем комментарии в БД...")
		created_comments = comment_repo.bulk_create(domain_comments)
		logger.info(f"Успешно сохранено комментариев: {len(created_comments)}")
		return created_comments
	
	logger.info("Нет комментариев для сохранения")
	return []