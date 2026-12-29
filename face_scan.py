"""Local opt-in face-in-frame index. No speaker attribution or identity database."""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Callable

MODEL_ROOT = Path(__file__).resolve().parent / "models" / "faces"
YUNET = "face_detection_yunet_2026may.onnx"
SFACE = "face_recognition_sface_2021dec.onnx"
MATCH_COSINE = 0.45  # Conservative MVP setting; not calibrated to a target population.
SAMPLE_SECONDS = 1.0
MAX_SAMPLES = 1800
MAX_IMAGE_BYTES = 12 * 1024 * 1024


def sample_frames(total: int, fps: float) -> range:
    if total <= 0 or not math.isfinite(fps) or fps <= 0:
        raise ValueError("Could not read the video's frame count or frame rate.")
    step = max(1, math.ceil(fps * SAMPLE_SECONDS), math.ceil(total / MAX_SAMPLES))
    return range(0, total, step)


def scan(
    video_path: Path,
    reference_path: Path,
    progress: Callable[[int], None] | None = None,
) -> list[float]:
    """Return times (seconds) where an opted-in reference face may be visible.

    Compute features in memory only. No reference photo or face template is
    written by this module. Detection does not imply the person is speaking.
    Progress callback, if provided, receives integer percentages from 0 to 100.
    """
    try:
        import cv2 as cv
        import numpy as np
    except ImportError as exc:
        raise RuntimeError("Install opencv-python-headless and numpy to use the face filter.") from exc

    paths = [MODEL_ROOT / YUNET, MODEL_ROOT / SFACE]
    if any(not path.is_file() for path in paths):
        raise RuntimeError("YuNet or SFace weights are missing. See FACE_SETUP.md.")
    reference_path = Path(reference_path)
    if not reference_path.is_file() or not 0 < reference_path.stat().st_size <= MAX_IMAGE_BYTES:
        raise ValueError("Use a JPEG or PNG reference photo up to 12 MB.")
    reference = cv.imdecode(np.frombuffer(reference_path.read_bytes(), dtype=np.uint8), cv.IMREAD_COLOR)
    if reference is None:
        raise ValueError("Could not decode the reference photo.")

    try:
        detector = cv.FaceDetectorYN.create(str(paths[0]), "", (320, 320), 0.85, 0.3, 500)
        recognizer = cv.FaceRecognizerSF.create(str(paths[1]), "")
    except cv.error as exc:
        raise RuntimeError("Could not load the face models. Check that both ONNX files are complete.") from exc

    def detect(frame):
        h, w = frame.shape[:2]
        scale = min(1.0, 960 / max(h, w))
        if scale < 1:
            frame = cv.resize(frame, (max(1, round(w * scale)), max(1, round(h * scale))), interpolation=cv.INTER_AREA)
        detector.setInputSize((frame.shape[1], frame.shape[0]))
        _, found = detector.detect(frame)
        return frame, [] if found is None else list(found)

    def features(img, face):
        aligned = recognizer.alignCrop(img, face)
        return recognizer.feature(aligned).copy()

    try:
        reference, faces = detect(reference)
        if len(faces) != 1 or min(faces[0][2:4]) < 32:
            raise ValueError("The reference photo needs exactly one clearly visible face.")
        target = features(reference, faces[0])
    except cv.error as exc:
        raise ValueError("The reference photo could not be processed.") from exc

    cap = cv.VideoCapture(str(Path(video_path)))
    try:
        if not cap.isOpened():
            raise ValueError("Could not open the video with OpenCV.")
        length = cap.get(cv.CAP_PROP_FRAME_COUNT)
        fps = cap.get(cv.CAP_PROP_FPS)
        positions = sample_frames(int(length) if math.isfinite(length) else 0, fps)
        matches, decoded = [], 0
        if progress:
            progress(0)
        last_report = 0
        for index, frame_number in enumerate(positions, 1):
            if index == 1 or cap.set(cv.CAP_PROP_POS_FRAMES, frame_number):
                ok, frame = cap.read()
                if ok and frame is not None:
                    decoded += 1
                    frame, candidates = detect(frame)
                    for face in candidates:
                        if min(face[2:4]) < 32:
                            continue
                        score = recognizer.match(target, features(frame, face), cv.FaceRecognizerSF_FR_COSINE)
                        if math.isfinite(score) and score >= MATCH_COSINE:
                            matches.append(round(frame_number / fps, 3))
                            break
            percent = min(99, index * 100 // len(positions))
            if progress and percent > last_report:
                progress(percent)
                last_report = percent
        if not decoded:
            raise ValueError("The video's sampled frames could not be decoded.")
        if decoded < max(1, math.ceil(len(positions) * 0.8)):
            raise ValueError("The scan stopped because too many sampled frames could not be decoded.")
        if progress:
            progress(100)
        return matches
    except cv.error as exc:
        raise RuntimeError("OpenCV could not complete this face scan.") from exc
    finally:
        cap.release()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Local face-in-frame timestamps")
    parser.add_argument("video", type=Path)
    parser.add_argument("reference_photo", type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(scan(args.video, args.reference_photo)))
    except (OSError, ValueError, RuntimeError) as error:
        parser.exit(1, f"{error}\n")

