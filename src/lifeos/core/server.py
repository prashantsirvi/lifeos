from __future__ import annotations

import logging
import threading
import time
import urllib.error
import urllib.request

import uvicorn
from fastapi import FastAPI

logger = logging.getLogger(__name__)


def serve_in_thread(app: FastAPI, host: str, port: int) -> uvicorn.Server:
    config = uvicorn.Config(
        app,
        host=host,
        port=port,
        log_level="warning",
        access_log=False,
        lifespan="on",
    )
    server = uvicorn.Server(config)
    server.install_signal_handlers = False
    thread = threading.Thread(target=server.run, name="lifeos-core", daemon=True)
    thread.start()
    return server


def wait_until_healthy(host: str, port: int, timeout: float = 20.0) -> bool:
    url = f"http://{host}:{port}/health"
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        try:
            with urllib.request.urlopen(url, timeout=0.5) as response:
                if response.status == 200:
                    return True
        except (urllib.error.URLError, TimeoutError, ConnectionError, OSError):
            time.sleep(0.12)
    logger.error("LifeOS core did not become healthy at %s", url)
    return False
