from celery import Celery
from .settings import settings

celery_broker = settings.REDIS_URL
celery_backend = settings.REDIS_URL

celery_app = Celery("enrollment_tasks", broker=celery_broker, backend=celery_backend)
celery_app.conf.task_always_eager = settings.CELERY_TASK_ALWAYS_EAGER

enqueue_enrollment = celery_app.task(name="enqueue_enrollment")(lambda payload: None)
