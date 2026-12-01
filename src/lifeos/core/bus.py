from __future__ import annotations

import logging
import threading
from collections.abc import Callable

from lifeos.db.models import Event

logger = logging.getLogger(__name__)

EventCallback = Callable[[Event], None]


class EventBus:
    """In-process publish/subscribe. Thread-safe so the HTTP thread can notify the UI."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._subscribers: list[EventCallback] = []

    def subscribe(self, callback: EventCallback) -> None:
        with self._lock:
            self._subscribers.append(callback)

    def unsubscribe(self, callback: EventCallback) -> None:
        with self._lock:
            self._subscribers = [item for item in self._subscribers if item is not callback]

    def publish(self, event: Event) -> None:
        with self._lock:
            subscribers = list(self._subscribers)
        for callback in subscribers:
            try:
                callback(event)
            except Exception:
                logger.exception("Event subscriber failed for %s", event.event_type)
