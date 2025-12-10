from __future__ import annotations

import logging
import vk_api

from typing import Any, Dict, Iterable, Optional, Callable
from vk_api.tools import VkTools

logger = logging.getLogger(__name__)


class VKClient:
	"""Клиент для работы с VK API.
	
	Использует токен доступа пользователя/сообщества и `VkTools.get_all()`
	для получения всех страниц выдачи метода `wall.getComments`.
	"""

	def __init__(
		self,
		access_token: Optional[str] = None,
		api_version: str = "5.154",
		login: Optional[str] = None,
		password: Optional[str] = None,
		auth_handler: Optional[Callable[[], tuple[str, bool]]] = None,
	) -> None:
		"""Инициализирует клиент VK API.
		
		Args:
			access_token: Токен доступа VK API
			api_version: Версия VK API
			login: Логин для авторизации
			password: Пароль для авторизации
			auth_handler: Обработчик двухфакторной аутентификации
		"""
		self.api_version = api_version
		self.vk_session = None
		self.vk = None
		
		if access_token:
			self.vk_session = vk_api.VkApi(token=access_token, api_version=api_version)
			self.vk = self.vk_session.get_api()
		elif login and password:
			self.vk_session = vk_api.VkApi(
				login=login,
				password=password,
				api_version=api_version,
				auth_handler=auth_handler
			)
			self.vk_session.auth()
			self.vk = self.vk_session.get_api()
		else:
			raise ValueError("Необходимо указать либо access_token, либо login и password")

	def ping(self) -> bool:
		"""Проверяет доступность VK API.
		
		Returns:
			bool: True если API доступен, False иначе
		"""
		try:
			self.vk.users.get()
			return True
		except Exception as e:
			logger.error(f"Ошибка при проверке доступности VK API: {e}")
			return False

	def get_post(self, owner_id: int, post_id: int) -> Optional[Dict[str, Any]]:
		"""Получает информацию о посте.
		
		Args:
			owner_id: ID владельца стены
			post_id: ID поста
			
		Returns:
			Dict с информацией о посте или None если пост не найден
		"""
		try:
			response = self.vk.wall.getById(
				posts=[f"{owner_id}_{post_id}"],
				extended=1
			)
			
			if response and "items" in response and response["items"]:
				logger.info(f"Получена информация о посте {post_id}")
				return response["items"][0]
			logger.warning(f"Пост {post_id} не найден")
			return None
			
		except Exception as e:
			logger.error(f"Ошибка при получении поста {post_id}: {e}")
			return None

	def get_comments(
		self,
		owner_id: int,
		post_id: int,
		sort: str = "asc",
		include_likes: bool = False,
		thread_items_count: int = 10,
		start_comment_id: Optional[int] = None,
	) -> Iterable[Dict[str, Any]]:
		"""Получает комментарии к посту.
		
		Args:
			owner_id: ID владельца стены
			post_id: ID поста
			sort: Порядок сортировки ("asc" или "desc")
			include_likes: Включать ли информацию о лайках
			thread_items_count: Количество комментариев в ветке (максимум 10 для VK API)
			start_comment_id: ID комментария для начала выборки
		
		Yields:
			Dict с информацией о комментарии
		"""
		try:
			# Создаем инструмент для получения всех страниц
			vk_tools = VkTools(self.vk)
			
			# Параметры для запроса
			params = {
				"owner_id": owner_id,
				"post_id": post_id,
				"sort": sort,
				"extended": 1,
				"thread_items_count": min(thread_items_count, 10),  # Ограничиваем максимум 10
			}
			
			if start_comment_id:
				params["start_comment_id"] = start_comment_id
			
			logger.info(f"Запрашиваем комментарии с параметрами: {params}")
			
			# Получаем все комментарии
			comments = vk_tools.get_all(
				"wall.getComments",
				max_count=100,  # Увеличиваем max_count для получения большего количества страниц
				values=params
			)
			
			logger.info(f"VK API вернул {len(comments['items'])} комментариев")
			
			# Обрабатываем каждый комментарий
			for comment in comments["items"]:
				yield comment
				
		except Exception as e:
			logger.error(f"Ошибка при получении комментариев: {e}")
			return

	def get_comment_replies(
		self,
		owner_id: int,
		post_id: int,
		comment_id: int,
		sort: str = "asc",
		include_likes: bool = False,
	) -> Iterable[Dict[str, Any]]:
		"""Получает ответы на конкретный комментарий.
		
		Args:
			owner_id: ID владельца стены
			post_id: ID поста
			comment_id: ID комментария, на который нужно получить ответы
			sort: Порядок сортировки ("asc" или "desc")
			include_likes: Включать ли информацию о лайках
		
		Yields:
			Dict с информацией о комментарии-ответе
		"""
		try:
			# Создаем инструмент для получения всех страниц
			vk_tools = VkTools(self.vk)
			
			# Параметры для запроса
			params = {
				"owner_id": owner_id,
				"post_id": post_id,
				"comment_id": comment_id,
				"sort": sort,
				"extended": 1,
			}
			
			logger.info(f"Запрашиваем ответы на комментарий {comment_id} с параметрами: {params}")
			
			# Получаем все ответы
			replies = vk_tools.get_all(
				"wall.getComments",
				max_count=100,
				values=params
			)
			
			logger.info(f"VK API вернул {len(replies['items'])} ответов на комментарий {comment_id}")
			
			# Обрабатываем каждый ответ
			for reply in replies["items"]:
				yield reply
				
		except Exception as e:
			logger.error(f"Ошибка при получении ответов на комментарий {comment_id}: {e}")
			return 