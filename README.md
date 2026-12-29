# ClipFind

English · [Русский](README.ru.md) · [Қазақша](README.kk.md)

**Find spoken moments in video and export them as clips.** Load a recording, search the transcript, jump to the matching timestamp, and download an MP4. ClipFind runs in your browser and processes the media and search queries on your own computer.

[![ClipFind showing a transcript match and its timestamp](demo/preview.png)](demo/clipfind-demo.mp4)

[Watch a short demo](demo/clipfind-demo.mp4) · [Benchmarks and limitations (Russian)](benchmarks/README.md)

## From recording to clip

```mermaid
flowchart LR
    A["Browser: upload a video"] --> B["FastAPI: local working copy"]
    B --> C["FFmpeg: mono audio at 16 kHz"]
    C --> D["Voice activity detection and speech recognition"]
    D --> E["Timestamped transcript"]
    E --> F["Exact, word-form or semantic search"]
    F --> G["Jump to the match"]
    G --> H["FFmpeg: export an MP4 clip"]
    B --> I["Optional: find a face using a reference photo"]
```

1. Choose an MP4, MOV, or WebM file and select the spoken language. H.264 video with AAC audio in an MP4 container is the most reliable option for browser playback.
2. Search for a phrase or name **in the transcript**. Use exact matches, common word forms, or similar meanings. Click a timestamp to jump to that part of the video.
3. Choose **Вырезать** (Cut), set the start and end, and download an MP4. Clips can be 0.2 seconds to 5 minutes long. The original file is not modified.

The interface shown in the demo is in Russian. The spoken language is set separately and can be Kazakh, Russian, or English.

Searching for a name tells you **where it was said**. A separate reference-photo filter tells you **where a matching face is visible**. The filter does not know anyone's name, identify who is speaking, or authenticate anyone. ClipFind does not separate the transcript by speaker. Use a reference photo of one consenting adult. Brief appearances, small faces in wide shots, and blurry faces may be missed.

## Stack and model choices

| Component | Implementation |
|---|---|
| Interface and API | JavaScript, HTML/CSS, Python 3.12, FastAPI, and Uvicorn |
| Audio extraction and clip export | FFmpeg and FFprobe; H.264/AAC output |
| Kazakh (when explicitly selected) | FastConformer Hybrid Large, using OpenVoiceOS's ONNX CTC export and ONNX Runtime on CPU |
| Russian and English | Whisper large-v3-turbo through faster-whisper / CTranslate2 on CPU or a configured CUDA setup |
| Semantic search | Local multilingual-e5-small; exact and word-form search do not require it |
| Face-in-frame filter | OpenCV, YuNet, and SFace; face embeddings are not written to disk |

**Why FastConformer for Kazakh?** On the same 12 Kazakh FLEURS recordings, the ClipFind FastConformer pipeline with voice activity detection scored **14.04% word error rate (WER)** against **25.44%** for Whisper Turbo, and recovered **10/12** test phrases versus **8/12**. Whisper Turbo scored a lower WER in the Russian sample (4.12% versus 11.11% for FastConformer without VAD), so it remains the Russian model. The English run used Turbo. These are small read-speech samples, not a guarantee of performance on interviews. See the [test protocol, recordings and alternatives](benchmarks/README.md).

Whisper auto-detection selects one language. The optional Kazakh/Russian mixed-speech beta is not covered by the reported single-language results.

## Install and run on Windows

Install **Python 3.12** and make sure **FFmpeg and FFprobe** are on your `PATH`. In PowerShell, from the repository root:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe setup_models.py
```

Open `Start ClipFind.cmd` or run:

```powershell
.\.venv\Scripts\python.exe -m uvicorn app:app --host 127.0.0.1 --port 8876
```

Open [127.0.0.1:8876](http://127.0.0.1:8876). Internet access is needed to install dependencies and download the model weights once. Processing works offline after setup. CUDA is optional; set `$env:CLIPFIND_ASR_DEVICE = "cpu"` before launch to force Whisper to run on CPU.

## Local storage and limits

- The default limit is **4 GiB and 2 hours per video**. Change the file-size limit with `CLIPFIND_UPLOAD_LIMIT_MIB`. ClipFind checks available disk space, processes jobs one at a time, and lets you cancel uploads or processing.
- Failed or cancelled jobs remove the working copy. Completed, unsaved copies are retained for playback and export; remove them in the interface or shut down the server normally. A forced stop can leave temporary files behind.
- Saving a project keeps a separate local copy of the video and any transcript edits. Deleting that project does not delete the source file. The reference photo is removed after searching and is not saved with the project.
- The server listens on `127.0.0.1` only and is not intended to be exposed to the internet. Private test recordings, facial data, and model weights are not included in this repository.

Run the regression suite with `python -m unittest discover -s tests -v` in the project environment. Model-dependent tests need the relevant local weights.

## License

ClipFind source code is available under the [MIT License](LICENSE). Model weights and third-party materials retain their own license terms.
