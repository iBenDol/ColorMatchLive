"""Main window UI for ColorMatchLive."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

import cv2
from PySide6 import QtCore, QtGui, QtWidgets

from ..controller import VideoController
from ..video_capture import VideoSourceConfig, VideoSourceType


@dataclass
class PreviewSettings:
    width: int
    height: int
    fps: int


class MainWindow(QtWidgets.QMainWindow):
    """Primary application window."""

    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("ColorMatchLive")
        self._controller = VideoController()
        self._timer = QtCore.QTimer(self)
        self._timer.timeout.connect(self._update_preview)

        self._preview_label = QtWidgets.QLabel("No video")
        self._preview_label.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
        self._preview_label.setMinimumSize(640, 360)
        self._preview_label.setStyleSheet("background-color: #202020; color: #e0e0e0;")

        self._source_combo = QtWidgets.QComboBox()
        self._source_combo.addItems([source.value for source in VideoSourceType])
        self._source_input = QtWidgets.QLineEdit("0")

        self._resolution_combo = QtWidgets.QComboBox()
        self._resolution_combo.addItems(["640x360", "1280x720", "1920x1080"])
        self._fps_combo = QtWidgets.QComboBox()
        self._fps_combo.addItems(["15", "24", "30", "60"])

        self._start_button = QtWidgets.QPushButton("Start Capture")
        self._stop_button = QtWidgets.QPushButton("Stop Capture")
        self._status_label = QtWidgets.QLabel("Status: idle")

        self._start_button.clicked.connect(self._start_capture)
        self._stop_button.clicked.connect(self._stop_capture)
        self._resolution_combo.currentTextChanged.connect(self._restart_capture_if_active)
        self._fps_combo.currentTextChanged.connect(self._restart_capture_if_active)

        controls_layout = QtWidgets.QFormLayout()
        controls_layout.addRow("Source type", self._source_combo)
        controls_layout.addRow("Source", self._source_input)
        controls_layout.addRow("Resolution", self._resolution_combo)
        controls_layout.addRow("Preview FPS", self._fps_combo)

        buttons_layout = QtWidgets.QHBoxLayout()
        buttons_layout.addWidget(self._start_button)
        buttons_layout.addWidget(self._stop_button)

        sidebar_layout = QtWidgets.QVBoxLayout()
        sidebar_layout.addLayout(controls_layout)
        sidebar_layout.addLayout(buttons_layout)
        sidebar_layout.addWidget(self._status_label)
        sidebar_layout.addStretch()

        main_layout = QtWidgets.QHBoxLayout()
        main_layout.addWidget(self._preview_label, stretch=3)
        main_layout.addLayout(sidebar_layout, stretch=1)

        container = QtWidgets.QWidget()
        container.setLayout(main_layout)
        self.setCentralWidget(container)

    def closeEvent(self, event: QtGui.QCloseEvent) -> None:  # noqa: N802
        self._controller.stop()
        event.accept()

    def _current_preview_settings(self) -> PreviewSettings:
        width, height = self._resolution_combo.currentText().split("x")
        return PreviewSettings(width=int(width), height=int(height), fps=int(self._fps_combo.currentText()))

    def _current_source_type(self) -> VideoSourceType:
        return VideoSourceType(self._source_combo.currentText())

    def _build_config(self) -> VideoSourceConfig:
        preview = self._current_preview_settings()
        return VideoSourceConfig(
            source_type=self._current_source_type(),
            source=self._source_input.text().strip() or "0",
            width=preview.width,
            height=preview.height,
            fps=preview.fps,
        )

    def _start_capture(self) -> None:
        config = self._build_config()
        self._controller.start(config)
        self._timer.start(int(1000 / max(config.fps, 1)))
        self._status_label.setText("Status: capturing")

    def _stop_capture(self) -> None:
        self._timer.stop()
        self._controller.stop()
        self._preview_label.setText("No video")
        self._status_label.setText("Status: stopped")

    def _restart_capture_if_active(self) -> None:
        if self._timer.isActive():
            self._start_capture()

    def _update_preview(self) -> None:
        frame = self._controller.buffer.latest_frame()
        if frame is None:
            error = self._controller.capture_error()
            if error:
                self._status_label.setText(f"Status: {error}")
            return
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        height, width, channels = rgb_frame.shape
        bytes_per_line = channels * width
        image = QtGui.QImage(
            rgb_frame.data, width, height, bytes_per_line, QtGui.QImage.Format.Format_RGB888
        )
        pixmap = QtGui.QPixmap.fromImage(image)
        scaled = pixmap.scaled(
            self._preview_label.size(), QtCore.Qt.AspectRatioMode.KeepAspectRatio
        )
        self._preview_label.setPixmap(scaled)
        frames_seen, shape = self._controller.analysis_status
        if shape:
            self._status_label.setText(
                f"Status: capturing • frames analyzed {frames_seen} • last {shape[1]}x{shape[0]}"
            )


def build_application(argv: Optional[list[str]] = None) -> tuple[QtWidgets.QApplication, MainWindow]:
    """Create the Qt application instance."""

    app = QtWidgets.QApplication(argv or [])
    window = MainWindow()
    window.resize(1200, 700)
    window.show()
    app.main_window = window
    return app, window
