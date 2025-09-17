from celery import Celery
from api.settings import settings

celery_app = Celery("processor", broker=settings.REDIS_URL, backend=settings.REDIS_URL)
celery_app.conf.task_always_eager = settings.CELERY_TASK_ALWAYS_EAGER
