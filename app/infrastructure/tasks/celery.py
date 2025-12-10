import logging
from typing import List, Dict, Any, Optional
from celery import current_app
from app.infrastructure.clients.celery import celery_app
from app.infrastructure.db.engine import SessionLocal
from app.infrastructure.repositories.comment import CommentRepositorySQLAlchemy
from app.infrastructure.repositories.post import PostRepositorySQLAlchemy
from app.infrastructure.repositories.account import AccountRepositorySQLAlchemy
from app.application.use_cases.comments.sync import sync_comments_from_vk

logger = logging.getLogger(__name__)


@celery_app.task(bind=True, name='sync_comments_from_vk_task')
def sync_comments_from_vk_task(
    self,
    owner_id: int,
    post_id: int,
    sort: str = "asc",
    include_likes: bool = False,
    thread_items_count: int = 10,
    start_comment_id: Optional[int] = None,
) -> Dict[str, Any]:
    """Celery задача для синхронизации комментариев из VK.
    
    Args:
        self: Celery task instance
        owner_id: ID владельца стены
        post_id: ID поста
        sort: Порядок сортировки
        include_likes: Включать ли информацию о лайках
        thread_items_count: Количество комментариев в ветке
        start_comment_id: ID комментария для начала выборки
        
    Returns:
        Dict с результатом выполнения задачи
    """
    task_id = self.request.id
    logger.info(f"Начинаем выполнение задачи синхронизации комментариев {task_id} для поста {post_id}")
    
    try:
        # Создаем сессию базы данных
        session = SessionLocal()
        
        try:
            # Создаем репозитории
            comment_repo = CommentRepositorySQLAlchemy(session)
            post_repo = PostRepositorySQLAlchemy(session)
            account_repo = AccountRepositorySQLAlchemy(session)
            
            # Обновляем статус задачи
            self.update_state(
                state='PROGRESS',
                meta={'status': 'Инициализация репозиториев...', 'progress': 10}
            )
            
            # Выполняем синхронизацию комментариев
            logger.info(f"Запускаем синхронизацию комментариев для поста {post_id}")
            self.update_state(
                state='PROGRESS',
                meta={'status': 'Синхронизация комментариев...', 'progress': 50}
            )
            
            # Здесь нужно вызвать синхронную версию функции синхронизации
            # Поскольку Celery работает в синхронном режиме
            synced_comments = sync_comments_from_vk_sync(
                comment_repo=comment_repo,
                post_repo=post_repo,
                account_repo=account_repo,
                owner_id=owner_id,
                post_id=post_id,
                sort=sort,
                include_likes=include_likes,
                thread_items_count=thread_items_count,
                start_comment_id=start_comment_id,
            )
            
            # Обновляем статус задачи
            self.update_state(
                state='PROGRESS',
                meta={'status': 'Завершение...', 'progress': 90}
            )
            
            result = {
                'status': 'SUCCESS',
                'message': f'Синхронизировано {len(synced_comments)} комментариев',
                'comments_count': len(synced_comments),
                'comments': [comment.to_dict() for comment in synced_comments]
            }
            
            logger.info(f"Задача {task_id} выполнена успешно. Синхронизировано {len(synced_comments)} комментариев")
            return result
            
        finally:
            # Закрываем сессию
            session.close()
            
    except Exception as e:
        error_msg = f"Ошибка при выполнении задачи синхронизации комментариев: {str(e)}"
        logger.error(f"Задача {task_id} завершилась с ошибкой: {error_msg}")
        
        # Обновляем статус задачи с ошибкой
        self.update_state(
            state='FAILURE',
            meta={'status': 'Ошибка', 'error': error_msg}
        )
        
        raise Exception(error_msg)


def sync_comments_from_vk_sync(
    comment_repo: CommentRepositorySQLAlchemy,
    post_repo: PostRepositorySQLAlchemy,
    account_repo: AccountRepositorySQLAlchemy,
    owner_id: int,
    post_id: int,
    sort: str = "asc",
    include_likes: bool = False,
    thread_items_count: int = 10,
    start_comment_id: Optional[int] = None,
) -> List:
    """Синхронная версия функции синхронизации комментариев для использования в Celery.
    
    Эта функция дублирует логику из sync_comments_from_vk, но работает синхронно.
    """
    from datetime import datetime
    from app.domain.entities.comment import Comment
    from app.domain.entities.post import Post
    from app.infrastructure.clients.vk_client import VKClient
    from app.application.dtos.comment import CommentDTO
    from app.application.services.comment_converter import CommentConverter
    
    logger.info(f"Начинаем синхронную синхронизацию комментариев для поста {post_id}")
    
    # Выбираем VK аккаунт с наименьшим количеством потраченных токенов
    try:
        logger.info("Ищем VK аккаунт с наименьшим количеством потраченных API токенов")
        account = account_repo.get_least_used()
        logger.info(f"Получен аккаунт из репозитория: {account}")
        
        if not account:
            logger.warning("Репозиторий вернул None")
            raise ValueError("Нет доступных VK аккаунтов")
        
        logger.info(f"Выбран VK аккаунт: {account.login} (ID: {account.id}, потрачено токенов: {account.api_tokens_spent})")
    except Exception as e:
        logger.error(f"Ошибка в get_least_used_vk_account: {e}")
        raise ValueError(f"Ошибка получения VK аккаунта: {e}")
    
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


