import logging
from app.domain.entities.account import Account
from app.domain.interfaces.account import AccountRepositoryInterface

logger = logging.getLogger(__name__)


async def create_vk_account(
	account_repo: AccountRepositoryInterface,
	login: str,
	access_token: str,
) -> Account:
	"""Создает новый VK аккаунт.
	
	Args:
		account_repo: Репозиторий VK аккаунтов
		login: Логин VK аккаунта
		access_token: Access token VK аккаунта
		
	Returns:
		Account: Созданный VK аккаунт
		
	Raises:
		ValueError: Если аккаунт с таким логином уже существует или невалидные данные
	"""
	logger.info(f"Создаем VK аккаунт для логина: {login}")
	
	# Проверяем, не существует ли уже аккаунт с таким логином
	existing_account = account_repo.get_by_login(login)
	if existing_account:
		raise ValueError(f"VK аккаунт с логином {login} уже существует")
	
	# Проверяем валидность данных
	if not login or not access_token:
		raise ValueError("Логин и access token не могут быть пустыми")
	
	# Создаем аккаунт
	account = Account(
		id=0,  # Будет установлен при сохранении
		login=login,
		access_token=access_token,
		api_tokens_spent=0,
		is_active=True,
	)
	
	created_account = account_repo.create(account)
	logger.info(f"VK аккаунт успешно создан: {created_account.login} (ID: {created_account.id})")
	return created_account