from datetime import datetime
import logging

from app.domain.entities.post import Post
from app.domain.entities.account import Account
from app.domain.interfaces.post import PostRepositoryInterface
from app.domain.interfaces.account import AccountRepositoryInterface
from app.infrastructure.clients.vk_client import VKClient
from app.application.use_cases.vk_accounts.get_least_used import get_least_used_vk_account

logger = logging.getLogger(__name__)


async def sync_post_from_vk(
	post_repo: PostRepositoryInterface,
	account_repo: AccountRepositoryInterface,
	owner_id: int,
	post_id: int,
) -> Post:
	"""Синхронизирует пост из VK с базой данных.
	
	Args:
		post_repo: Репозиторий постов
		account_repo: Репозиторий VK аккаунтов
		owner_id: ID владельца стены
		post_id: ID поста
		
	Returns:
		Post: Синхронизированный пост
	"""
	logger.info(f"Начинаем синхронизацию поста {post_id}")
	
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
	
	# Получаем информацию о посте из VK
	post_data = vk_client.get_post(owner_id, post_id)
	if not post_data:
		raise ValueError(f"Пост {post_id} не найден в VK")
	
	logger.info(f"Получены данные поста: {post_data['id']}")
	
	# Создаем доменную сущность поста
	post = Post(
		post_id=post_data.get("id"),  # Используем post_id вместо id
		group_id=owner_id,  # Используем group_id вместо owner_id
		text=post_data.get("text", ""),
		created_at=datetime.fromtimestamp(post_data["date"]),
		likes_count=post_data.get("likes", {}).get("count", 0),
		reposts_count=post_data.get("reposts", {}).get("count", 0),
		comments_count=post_data.get("comments", {}).get("count", 0),
		views_count=post_data.get("views", {}).get("count", 0),
	)
	
	# Сохраняем пост в базу данных
	created_post = post_repo.create(post)
	logger.info(f"Пост успешно сохранен: {created_post.post_id}")
	
	return created_post