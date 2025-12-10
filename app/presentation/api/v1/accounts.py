from fastapi import APIRouter, Depends, HTTPException
from typing import List
from app.application.use_cases.vk_accounts.create import create_vk_account
from app.application.use_cases.vk_accounts.get_least_used import get_least_used_vk_account
from app.infrastructure.repositories.account import AccountRepositorySQLAlchemy
from .deps import get_vk_account_repo

router = APIRouter(prefix="/vk-accounts", tags=["vk-accounts"])


@router.post("/")
async def api_create_vk_account(
	login: str,
	access_token: str,
	repo: AccountRepositorySQLAlchemy = Depends(get_vk_account_repo),
) -> dict:
	"""Создает новый VK аккаунт."""
	try:
		account = await create_vk_account(
			account_repo=repo,
			login=login,
			access_token=access_token,
		)
		return account.to_dict()
	except ValueError as e:
		raise HTTPException(status_code=400, detail=str(e))
	except Exception as e:
		raise HTTPException(status_code=500, detail=f"Ошибка создания аккаунта: {str(e)}")


@router.get("/")
async def api_list_vk_accounts(
	repo: AccountRepositorySQLAlchemy = Depends(get_vk_account_repo),
) -> List[dict]:
	"""Получает список всех VK аккаунтов."""
	try:
		accounts = repo.list()
		return [account.to_dict() for account in accounts]
	except Exception as e:
		raise HTTPException(status_code=500, detail=f"Ошибка получения аккаунтов: {str(e)}")


@router.get("/least-used")
async def api_get_least_used_vk_account(
	repo: AccountRepositorySQLAlchemy = Depends(get_vk_account_repo),
) -> dict:
	"""Получает VK аккаунт с наименьшим количеством потраченных API токенов."""
	try:
		account = await get_least_used_vk_account(account_repo=repo)
		return account.to_dict()
	except ValueError as e:
		raise HTTPException(status_code=404, detail=str(e))
	except Exception as e:
		raise HTTPException(status_code=500, detail=f"Ошибка получения аккаунта: {str(e)}")