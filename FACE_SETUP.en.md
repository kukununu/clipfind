# Local face-in-frame filter

[Қазақша](FACE_SETUP.md) · [Русская версия](FACE_SETUP.ru.md) · [Project](README.md)

This is an optional editorial index, not face authentication, speaker recognition or
a list of everyone in the video. Use a reference photo whose subject has agreed to
this use. A positive result means the model found a visually similar face in a
sampled frame; it does not mean that person was speaking.

## Setup

Python 3.12 on Windows was tested with `opencv-python-headless==5.1.0.95` and
NumPy. If OpenCV is not installed in your environment:

```powershell
python -m pip install opencv-python-headless==5.1.0.95
```

Put both weights in `models/faces/` next to the application. Download only the
weights, not any video, photos or templates:

| Weight and source | SHA-256 |
| --- | --- |
| [YuNet dynamic-shape ONNX](https://media.githubusercontent.com/media/opencv/opencv_zoo/main/models/face_detection_yunet/face_detection_yunet_2026may.onnx) ([MIT](https://github.com/opencv/opencv_zoo/blob/main/models/face_detection_yunet/LICENSE)) | ebafce4e3c118d6554634be5c27ab333b4c047a9a8c3faf1d7cf93101c22f0f0 |
| [SFace float ONNX](https://media.githubusercontent.com/media/opencv/opencv_zoo/main/models/face_recognition_sface/face_recognition_sface_2021dec.onnx) ([Apache 2.0](https://github.com/opencv/opencv_zoo/blob/main/models/face_recognition_sface/LICENSE)) | 0ba9fbfa01b5270c96627c4ef784da859931e02f04419c829e83484087c34e79 |

```powershell
python face_scan.py sample.mp4 reference.jpg
```

The command emits a JSON list of relative timestamps in seconds. The optional
Python progress callback gets integers 0–100. Only lightweight sampling metadata
and the returned timestamps need to enter the app's index. The face model
templates live only in memory during the scan.

## Limits

- One frame per second for typical videos; at most 1,800 frames across the
  input, so longer recordings are sampled more sparsely. Shot boundaries can
  be missed and timestamps are approximate for variable frame rate videos.
- The reference must be a clear picture of one face. Small, occluded or
  profile faces may be missed. There may be false matches. Do not treat an
  empty list as proof nobody appeared.
- The cosine threshold (0.45) is an initial heuristic. It is not a measured
  error rate, a probability, or a liveness check. Do not use this prototype
  for door access or account verification.
