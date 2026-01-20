"""Controller for managing video capture and analysis threads."""

from __future__ import annotations

import threading
from typing import Optional

from .video_capture import FrameAnalysisWorker, FrameBuffer, VideoCaptureWorker, VideoSourceConfig


class VideoController:
    """Coordinates capture and analysis workers."""

    def __init__(self) -> None:
        self._buffer = FrameBuffer()
        self._capture_worker: Optional[VideoCaptureWorker] = None
        self._analysis_worker: Optional[FrameAnalysisWorker] = None
        self._lock = threading.Lock()

    @property
    def buffer(self) -> FrameBuffer:
        return self._buffer

    @property
    def analysis_status(self) -> tuple[int, Optional[tuple[int, int, int]]]:
        if self._analysis_worker is None:
            return 0, None
        return self._analysis_worker.frames_seen, self._analysis_worker.last_shape

    def start(self, config: VideoSourceConfig) -> None:
        with self._lock:
            self.stop()
            self._capture_worker = VideoCaptureWorker(config, self._buffer)
            self._analysis_worker = FrameAnalysisWorker(self._buffer)
            self._capture_worker.start()
            self._analysis_worker.start()

    def stop(self) -> None:
        if self._capture_worker is not None:
            self._capture_worker.stop()
            self._capture_worker = None
        if self._analysis_worker is not None:
            self._analysis_worker.stop()
            self._analysis_worker = None

    def capture_error(self) -> Optional[str]:
        if self._capture_worker is None:
            return None
        return self._capture_worker.error
