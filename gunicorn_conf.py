import multiprocessing
from app.config import settings

# Server socket
bind = f"{settings.HOST}:{settings.PORT}"
backlog = 2048

# Worker processes
workers = settings.WORKERS
worker_class = "uvicorn.workers.UvicornWorker"
worker_connections = 1000
max_requests = 1000
max_requests_jitter = 100
preload_app = True
timeout = settings.REQUEST_TIMEOUT
keepalive = 2

# Logging
accesslog = "-"
errorlog = "-"
loglevel = settings.LOG_LEVEL.lower()
access_log_format = '%(h)s %(l)s %(u)s %(t)s "%(r)s" %(s)s %(b)s "%(f)s" "%(a)s" %(D)s'

# Process naming
proc_name = "portrait-bg-api"

# Server mechanics
daemon = False
pidfile = "/tmp/gunicorn.pid"
user = "appuser"
group = "appuser"
tmp_upload_dir = None

# Graceful shutdown
graceful_timeout = settings.GRACEFUL_SHUTDOWN_TIMEOUT

# SSL (if needed in future)
# keyfile = "/path/to/keyfile"
# certfile = "/path/to/certfile"

# Worker process settings
max_requests = settings.MAX_REQUESTS if hasattr(settings, 'MAX_REQUESTS') else 1000
preload_app = True

# When to respawn workers
max_age = 600  # Restart workers after 10 minutes
