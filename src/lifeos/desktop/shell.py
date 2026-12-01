from __future__ import annotations

import logging
import sys
from collections.abc import Callable

from PySide6.QtCore import Qt, QUrl
from PySide6.QtGui import QCloseEvent
from PySide6.QtWidgets import QApplication, QLabel, QMainWindow, QVBoxLayout, QWidget

from lifeos.api.app import create_fastapi_app
from lifeos.config import Settings
from lifeos.core.app import bootstrap, shutdown
from lifeos.core.context import LifeOSContext
from lifeos.core.server import serve_in_thread, wait_until_healthy
from lifeos.desktop.splash import SplashScreen

logger = logging.getLogger(__name__)


class LifeOSWindow(QMainWindow):
    def __init__(self, url: str, on_close: Callable[[], None]) -> None:
        super().__init__()
        self._on_close = on_close
        self.setWindowTitle("LifeOS")
        self.resize(1280, 820)
        self._closed = False
        try:
            from PySide6.QtWebEngineWidgets import QWebEngineView

            view = QWebEngineView(self)
            view.setUrl(QUrl(url))
            self.setCentralWidget(view)
        except ImportError:
            logger.exception("Qt WebEngine is unavailable")
            fallback = QLabel(
                f"Qt WebEngine is not installed.\nOpen this URL in a browser:\n{url}\n\n"
                "pip install PySide6"
            )
            fallback.setAlignment(Qt.AlignmentFlag.AlignCenter)
            fallback.setWordWrap(True)
            wrapper = QWidget()
            layout = QVBoxLayout(wrapper)
            layout.addWidget(fallback)
            self.setCentralWidget(wrapper)

    def closeEvent(self, event: QCloseEvent) -> None:
        if not self._closed:
            self._closed = True
            self._on_close()
        event.accept()


def _prepare_qt() -> None:
    QApplication.setAttribute(Qt.ApplicationAttribute.AA_ShareOpenGLContexts, True)


def run_desktop(settings: Settings) -> int:
    _prepare_qt()
    qt_app = QApplication(sys.argv)
    qt_app.setApplicationName("LifeOS")

    splash = SplashScreen()
    splash.show()
    qt_app.processEvents()

    splash.set_line("config", "online")
    qt_app.processEvents()

    splash.set_line("database", "starting")
    qt_app.processEvents()
    context: LifeOSContext = bootstrap(settings)
    splash.set_line("database", context.subsystems.get("database", "online"))
    splash.set_line("event_bus", context.subsystems.get("event_bus", "online"))
    splash.set_line("permissions", context.subsystems.get("permissions", "online"))
    splash.set_line("profile", context.subsystems.get("profile", "online"))
    qt_app.processEvents()

    fastapi_app = create_fastapi_app(context)
    splash.set_line("http_core", "starting")
    qt_app.processEvents()
    serve_in_thread(fastapi_app, settings.host, settings.port)

    healthy = wait_until_healthy(settings.host, settings.port)
    splash.set_line("http_core", "online" if healthy else "error")
    splash.set_line("pc_agent", context.subsystems.get("pc_agent", "standby"))
    splash.set_line("android_agent", context.subsystems.get("android_agent", "offline"))
    qt_app.processEvents()

    if not healthy:
        logger.error("Core failed to start; desktop will still open a fallback page")

    url = f"http://{settings.host}:{settings.port}/"

    def stop() -> None:
        try:
            shutdown(context)
        except Exception:
            logger.exception("Error while shutting down LifeOS")

    window = LifeOSWindow(url, stop)
    window.show()
    splash.close()
    return qt_app.exec()
