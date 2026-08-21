from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from deepface import DeepFace

from cv.camera import Camera, CameraError


class FaceRecognitionError(RuntimeError):
    pass


@dataclass(frozen=True)
class FaceRecognitionResult:
    verified: bool
    distance: float | None = None
    threshold: float | None = None
    model_name: str | None = None
    detector_backend: str | None = None


class FaceRecognitionService:
    def __init__(
        self,
        model_name: str = "Facenet512",
        detector_backend: str = "opencv",
        enforce_detection: bool = True,
    ) -> None:
        self.model_name = model_name
        self.detector_backend = detector_backend
        self.enforce_detection = enforce_detection
        self.camera = Camera()

    def capture_employee_face(self, output_path: str | Path) -> Path:
        try:
            return self.camera.capture_to_file(output_path)
        except CameraError as exc:
            raise FaceRecognitionError(str(exc)) from exc

    def verify_against_reference(self, face_image_path: str | Path, reference_image_path: str | Path) -> FaceRecognitionResult:
        try:
            result = DeepFace.verify(
                img1_path=str(face_image_path),
                img2_path=str(reference_image_path),
                model_name=self.model_name,
                detector_backend=self.detector_backend,
                enforce_detection=self.enforce_detection,
            )
        except Exception as exc:  # DeepFace raises library-specific errors across backends
            raise FaceRecognitionError(f"Face verification failed: {exc}") from exc

        return FaceRecognitionResult(
            verified=bool(result.get("verified", False)),
            distance=result.get("distance"),
            threshold=result.get("threshold"),
            model_name=result.get("model"),
            detector_backend=result.get("detector_backend", self.detector_backend),
        )

    def verify_employee(self, employee_reference_image: str | Path) -> FaceRecognitionResult:
        captured_face_path = Path("/tmp/visionasset-face-capture.jpg")
        face_path = self.capture_employee_face(captured_face_path)
        return self.verify_against_reference(face_path, employee_reference_image)
