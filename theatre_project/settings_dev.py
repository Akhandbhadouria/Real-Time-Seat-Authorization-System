"""
theatre_project/settings_dev.py
Development settings using SQLite — no PostgreSQL needed.
"""

from .settings import *

# Override database to use SQLite
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

# Use in-memory channel layer if Redis is not available
try:
    import channels_redis  # noqa
    # Redis is available — settings.py CHANNEL_LAYERS applies
except ImportError:
    CHANNEL_LAYERS = {
        "default": {
            "BACKEND": "channels.layers.InMemoryChannelLayer"
        }
    }

# Fallback to in-memory channel layer for dev (no Redis needed)
CHANNEL_LAYERS = {
    "default": {
        "BACKEND": "channels.layers.InMemoryChannelLayer"
    }
}

# Celery: use in-memory for dev
CELERY_TASK_ALWAYS_EAGER = True
CELERY_TASK_EAGER_PROPAGATES = True
