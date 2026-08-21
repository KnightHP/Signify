from __future__ import annotations

from pathlib import Path

import cv2


class CameraError(RuntimeError):
    pass


class Camera:
    def __init__(self, camera_index: int = 0) -> None:
        self.camera_index = camera_index

    def capture_frame(self) -> cv2.Mat:
        capture = cv2.VideoCapture(self.camera_index)
        try:
            if not capture.isOpened():
                raise CameraError(f"Unable to open camera index {self.camera_index}")

            success, frame = capture.read()
            if not success or frame is None:
                raise CameraError("Unable to capture frame from camera")

            return frame
        finally:
            capture.release()

    def capture_to_file(self, output_path: str | Path) -> Path:
        frame = self.capture_frame()
        path = Path(output_path)
        path.parent.mkdir(parents=True, exist_ok=True)

        if not cv2.imwrite(str(path), frame):
            raise CameraError(f"Unable to write captured frame to {path}")

        return path
