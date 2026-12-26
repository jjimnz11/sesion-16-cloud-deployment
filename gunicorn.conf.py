"""Configuro el puerto a través del entorno para ejecutar la misma imagen en la nube."""
import os

bind = f"0.0.0.0:{int(os.environ.get('PORT', '8000'))}"
workers = 2
threads = 2
timeout = 30
graceful_timeout = 15
accesslog = None
errorlog = '-'
worker_tmp_dir = '/tmp'
