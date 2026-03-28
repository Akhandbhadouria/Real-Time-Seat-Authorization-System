"""
theatre_project/__init__.py
Load Celery app at startup so @shared_task will use it.
"""

from .celery import app as celery_app

__all__ = ('celery_app',)
