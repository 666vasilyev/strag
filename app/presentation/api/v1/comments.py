from fastapi import APIRouter, Depends, HTTPException
from typing import List, Optional

from app.application.use_cases.comments import list
from app.application.use_cases.comments.sync import sync_comments_from_vk
from app.application.use_cases.comments.collect import collect_comments_from_vk
from app.infrastructure.repositories.comment import CommentRepositorySQLAlchemy
from app.infrastructure.repositories.post import PostRepositorySQLAlchemy
from app.infrastructure.repositories.account import AccountRepositorySQLAlchemy
from .deps import get_comment_repo, get_post_repo, get_vk_account_repo

router = APIRouter(prefix="/comments", tags=["comments"])


@router.get("/")
async def api_list_comments(owner_id: int, post_id: int, repo: CommentRepositorySQLAlchemy = Depends(get_comment_repo)) -> List[dict]:
	"""Получает список комментариев из базы данных."""
	items: List[dict] = []
	async for c in list.execute(repo, owner_id=owner_id, post_id=post_id):
		items.append(c.to_dict())
	return items


@router.post("/sync-from-vk")
async def api_sync_comments_from_vk(
	owner_id: int,
	post_id: int,
	sort: str = "asc",
	include_likes: bool = False,
	thread_items_count: int = 10,
	start_comment_id: Optional[int] = None,
) -> dict:
	"""Запускает синхронизацию комментариев из VK с базой данных в фоновом режиме."""
	try:
		from app.infrastructure.tasks.celery import sync_comments_from_vk_task
		
		# Запускаем Celery задачу
		task = sync_comments_from_vk_task.delay(
			owner_id=owner_id,
			post_id=post_id,
			sort=sort,
			include_likes=include_likes,
			thread_items_count=thread_items_count,
			start_comment_id=start_comment_id,
		)
		
		return {
			"message": "Задача синхронизации комментариев запущена",
			"task_id": task.id,
			"status": "PENDING",
			"status_url": f"/api/v1/comments/sync-status/{task.id}"
		}
		
	except Exception as e:
		raise HTTPException(status_code=500, detail=f"Ошибка запуска синхронизации: {str(e)}")


@router.get("/sync-status/{task_id}")
async def api_get_sync_status(task_id: str) -> dict:
	"""Получает статус задачи синхронизации комментариев."""
	try:
		from app.infrastructure.tasks.celery import sync_comments_from_vk_task
		
		# Получаем статус задачи
		task_result = sync_comments_from_vk_task.AsyncResult(task_id)
		
		if task_result.state == 'PENDING':
			response = {
				"task_id": task_id,
				"status": "PENDING",
				"message": "Задача ожидает выполнения..."
			}
		elif task_result.state == 'PROGRESS':
			response = {
				"task_id": task_id,
				"status": "PROGRESS",
				"progress": task_result.info.get('progress', 0),
				"message": task_result.info.get('status', 'Выполняется...')
			}
		elif task_result.state == 'SUCCESS':
			response = {
				"task_id": task_id,
				"status": "SUCCESS",
				"result": task_result.result
			}
		elif task_result.state == 'FAILURE':
			response = {
				"task_id": task_id,
				"status": "FAILURE",
				"error": str(task_result.info)
			}
		else:
			response = {
				"task_id": task_id,
				"status": task_result.state,
				"info": task_result.info
			}
		
		return response
		
	except Exception as e:
		raise HTTPException(status_code=500, detail=f"Ошибка получения статуса задачи: {str(e)}")


@router.get("/from-vk")
async def api_get_comments_from_vk(
	owner_id: int,
	post_id: int,
	sort: str = "asc",
	include_likes: bool = False,
	thread_items_count: int = 10,
	start_comment_id: Optional[int] = None,
	account_repo: AccountRepositorySQLAlchemy = Depends(get_vk_account_repo),
) -> List[dict]:
	"""Получает комментарии напрямую из VK API без сохранения в БД."""
	try:
		# Выбираем VK аккаунт
		from app.application.use_cases.vk_accounts.get_least_used import get_least_used_vk_account
		account = await get_least_used_vk_account(account_repo)
		
		# Создаем VK клиент с выбранным аккаунтом
		from app.infrastructure.clients.vk_client import VKClient
		vk_client = VKClient(access_token=account.access_token)
		
		# Увеличиваем счетчик токенов
		account_repo.increment_api_tokens(account.id, tokens=1)
		
		# Получаем комментарии
		comments = await collect_comments_from_vk(
			vk_client=vk_client,
			owner_id=owner_id,
			post_id=post_id,
			sort=sort,
			include_likes=include_likes,
			thread_items_count=thread_items_count,
			start_comment_id=start_comment_id,
		)
		
		return comments
		
	except Exception as e:
		raise HTTPException(status_code=500, detail=f"Ошибка получения комментариев: {str(e)}")