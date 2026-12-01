from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QLabel, QVBoxLayout, QWidget

SPLASH_STYLE = """
QWidget {
  background: #0c1016;
  color: #e8eef6;
  font-family: "Cascadia Code", "Consolas", "Segoe UI", monospace;
}
QLabel#title {
  color: #5ee0c3;
  letter-spacing: 0.22em;
  font-size: 18px;
  font-weight: 600;
}
QLabel#status {
  color: #8b9aab;
  font-size: 13px;
}
"""


class SplashScreen(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("LifeOS")
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint)
        self.setFixedSize(520, 340)
        self.setStyleSheet(SPLASH_STYLE)

        self._title = QLabel("LIFEOS  //  INITIALIZING")
        self._title.setObjectName("title")
        self._title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self._status = QLabel("starting")
        self._status.setObjectName("status")
        self._status.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        self._status.setWordWrap(True)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(36, 36, 36, 36)
        layout.addWidget(self._title)
        layout.addSpacing(18)
        layout.addWidget(self._status, stretch=1)

        self._lines: list[str] = []

    def set_line(self, name: str, state: str) -> None:
        padded = name.replace("_", " ").ljust(22, ".")
        line = f"{padded} {state.upper()}"
        updated = False
        prefix = name.replace("_", " ")
        for index, existing in enumerate(self._lines):
            if existing.startswith(prefix):
                self._lines[index] = line
                updated = True
                break
        if not updated:
            self._lines.append(line)
        self._status.setText("\n".join(self._lines))
