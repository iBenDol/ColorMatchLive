"""Video capture components for ColorMatchLive."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
import threading
import time
from typing import Optional

import cv2


class VideoSourceType(str, Enum):
    """Supported video source types."""

    WEBCAM = "Webcam"
    UTAP = "UTAP"
    NDI = "NDI"


@dataclass
class VideoSourceConfig:
    """Configuration for a video source."""

    source_type: VideoSourceType
    source: str
    width: int
    height: int
    fps: int


class FrameBuffer:
    """Thread-safe buffer for the latest video frame."""

    def __init__(self, max_frames: int = 2) -> None:
        self._frames: list[cv2.Mat] = []
        self._max_frames = max_frames
        self._lock = threading.Lock()

    def add_frame(self, frame: cv2.Mat) -> None:
        with self._lock:
            self._frames.append(frame)
            if len(self._frames) > self._max_frames:
                self._frames.pop(0)

    def latest_frame(self) -> Optional[cv2.Mat]:
        with self._lock:
            if not self._frames:
                return None
            return self._frames[-1]


class VideoCaptureWorker(threading.Thread):
    """Continuously captures frames in a background thread."""

    def __init__(self, config: VideoSourceConfig, buffer: FrameBuffer) -> None:
        super().__init__(daemon=True)
        self._config = config
        self._buffer = buffer
        self._stop_event = threading.Event()
        self._capture: Optional[cv2.VideoCapture] = None
        self.error: Optional[str] = None

    def run(self) -> None:
        source = self._parse_source(self._config)
        self._capture = cv2.VideoCapture(source)
        if not self._capture.isOpened():
            self.error = f"Unable to open source: {self._config.source}"
            return
        self._capture.set(cv2.CAP_PROP_FRAME_WIDTH, self._config.width)
        self._capture.set(cv2.CAP_PROP_FRAME_HEIGHT, self._config.height)
        self._capture.set(cv2.CAP_PROP_FPS, self._config.fps)
        target_interval = 1.0 / max(self._config.fps, 1)
        while not self._stop_event.is_set():
            start = time.time()
            ok, frame = self._capture.read()
            if ok:
                self._buffer.add_frame(frame)
            elapsed = time.time() - start
            if elapsed < target_interval:
                time.sleep(target_interval - elapsed)
        self._capture.release()

    def stop(self) -> None:
        self._stop_event.set()
        if self._capture is not None:
            self._capture.release()

    @staticmethod
    def _parse_source(config: VideoSourceConfig) -> str | int:
        if config.source_type in {VideoSourceType.WEBCAM, VideoSourceType.UTAP}:
            try:
                return int(config.source)
            except ValueError:
                return 0
        return config.source


class FrameAnalysisWorker(threading.Thread):
    """Background worker for lightweight frame analysis placeholders."""

    def __init__(self, buffer: FrameBuffer, poll_interval: float = 0.05) -> None:
        super().__init__(daemon=True)
        self._buffer = buffer
        self._poll_interval = poll_interval
        self._stop_event = threading.Event()
        self.frames_seen = 0
        self.last_shape: Optional[tuple[int, int, int]] = None

    def run(self) -> None:
        while not self._stop_event.is_set():
            frame = self._buffer.latest_frame()
            if frame is not None:
                self.frames_seen += 1
                self.last_shape = frame.shape
            time.sleep(self._poll_interval)

    def stop(self) -> None:
        self._stop_event.set()
