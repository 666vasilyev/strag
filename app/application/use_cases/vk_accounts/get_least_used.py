import logging
from app.domain.entities.account import Account
from app.domain.interfaces.account import AccountRepositoryInterface

logger = logging.getLogger(__name__)


async def get_least_used_vk_account(
	account_repo: AccountRepositoryInterface,
) -> Account:
	"""Получает VK аккаунт с наименьшим количеством потраченных API токенов.
	
	Args:
		account_repo: Репозиторий VK аккаунтов
		
	Returns:
		Account: VK аккаунт с наименьшим количеством потраченных токенов
		
	Raises:
		ValueError: Если нет доступных VK аккаунтов
	"""
	logger.info("Ищем VK аккаунт с наименьшим количеством потраченных API токенов")
	
	try:
		logger.info("Вызываем account_repo.get_least_used()...")
		account = account_repo.get_least_used()
		logger.info(f"Получен аккаунт из репозитория: {account}")
		
		if not account:
			logger.warning("Репозиторий вернул None")
			raise ValueError("Нет доступных VK аккаунтов")
		
		logger.info(f"Выбран VK аккаунт: {account.login} (ID: {account.id}, потрачено токенов: {account.api_tokens_spent})")
		return account
		
	except Exception as e:
		logger.error(f"Ошибка в get_least_used_vk_account: {e}")
		raise ValueError(f"Ошибка получения VK аккаунта: {e}")