# celery -A app.infrastructure.clients.celery worker --loglevel=info
# celery -A app.infrastructure.clients.celery beat --loglevel=info

from celery import Celery
from app.core.settings import settings


# Создание Celery приложения
celery_app = Celery(
    'vk_monitor',
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
    include=['app.infrastructure.tasks.celery']  # Автоматическое обнаружение задач
)
