from fastapi import APIRouter, Depends, HTTPException
from typing import List, Optional
from app.application.use_cases.posts.sync import sync_post_from_vk
from app.infrastructure.repositories.post import PostRepositorySQLAlchemy
from app.infrastructure.repositories.account import AccountRepositorySQLAlchemy
from .deps import get_post_repo, get_vk_account_repo

router = APIRouter(prefix="/posts", tags=["posts"])


@router.get("/")
async def api_list_posts(owner_id: int, repo: PostRepositorySQLAlchemy = Depends(get_post_repo)) -> List[dict]:
	"""Получает список постов из базы данных."""
	items: List[dict] = []
	async for p in repo.list_by_owner(owner_id):
		items.append(p.to_dict())
	return items


@router.post("/sync-from-vk")
async def api_sync_post_from_vk(
	owner_id: int,
	post_id: int,
	post_repo: PostRepositorySQLAlchemy = Depends(get_post_repo),
	account_repo: AccountRepositorySQLAlchemy = Depends(get_vk_account_repo),
) -> dict:
	"""Синхронизирует пост из VK с базой данных."""
	try:
		# Синхронизируем пост
		synced_post = await sync_post_from_vk(
			post_repo=post_repo,
			account_repo=account_repo,
			owner_id=owner_id,
			post_id=post_id,
		)
		
		return synced_post.to_dict()
		
	except Exception as e:
		raise HTTPException(status_code=500, detail=f"Ошибка синхронизации: {str(e)}")


@router.get("/from-vk")
async def api_get_post_from_vk(
	owner_id: int,
	post_id: int,
	account_repo: AccountRepositorySQLAlchemy = Depends(get_vk_account_repo),
) -> dict:
	"""Получает пост напрямую из VK API без сохранения в БД."""
	try:
		# Выбираем VK аккаунт
		from app.application.use_cases.vk_accounts.get_least_used import get_least_used_vk_account
		account = await get_least_used_vk_account(account_repo)
		
		# Создаем VK клиент
		from app.infrastructure.clients.vk_client import VKClient
		vk_client = VKClient(login=account.login, password=account.password)
		
		# Увеличиваем счетчик токенов
		account_repo.increment_api_tokens(account.id, tokens=1)
		
		# Получаем пост
		post_data = vk_client.get_post(owner_id, post_id)
		if not post_data:
			raise HTTPException(status_code=404, detail="Пост не найден в VK")
		
		return post_data
		
	except Exception as e:
		raise HTTPException(status_code=500, detail=f"Ошибка получения поста: {str(e)}")

