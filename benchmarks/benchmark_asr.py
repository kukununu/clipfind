"""Reproducible, local speech benchmark for ClipFind; downloads public FLEURS test recordings."""

import argparse
import csv
import importlib.metadata
import io
import json
import platform
import re
import subprocess
import tarfile
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from time import perf_counter
from urllib.request import urlopen, Request
from unicodedata import normalize
import wave

DATASET = "https://huggingface.co/datasets/google/fleurs"
CONFIGS = {"kk": "kk_kz", "ru": "ru_ru", "en": "en_us"}
ASR_REPO = "mobiuslabsgmbh/faster-whisper-large-v3-turbo"
SEARCH = re.compile(r"[^\w\s]+", re.UNICODE)


def words(text):
    return SEARCH.sub(" ", normalize("NFKC", text).casefold()).replace("_", " ").split()


def distance(actual, expected):
    line = list(range(len(actual) + 1))
    for i, ref in enumerate(expected, 1):
        row = [i]
        for j, hyp in enumerate(actual, 1):
            row.append(min(row[-1] + 1, line[j] + 1, line[j - 1] + (ref != hyp)))
        line = row
    return line[-1]


def fixtures(language, revision, count, folder):
    base = f"{DATASET}/resolve/{revision}/data/{CONFIGS[language]}"
    with urlopen(f"{base}/test.tsv", timeout=30) as source:
        rows = list(
            csv.reader(io.TextIOWrapper(source, encoding="utf-8"), delimiter="\t")
        )
    references = {r[1]: (r[0], r[2]) for r in rows if len(r) >= 3}
    request = Request(
        f"{base}/audio/test.tar.gz?download=true", headers={"Range": "bytes=0-67108863"}
    )
    selected, sentence_ids = [], set()
    with (
        urlopen(request, timeout=60) as source,
        tarfile.open(fileobj=source, mode="r|gz") as archive,
    ):
        for item in archive:
            name = item.name.rsplit("/", 1)[-1]
            if (
                not item.isfile()
                or name not in references
                or not re.fullmatch(r"[0-9]{1,40}\.wav", name)
            ):
                continue
            sentence_id, text = references[name]
            if sentence_id in sentence_ids:
                continue
            raw = folder / name
            raw.write_bytes(archive.extractfile(item).read())
            audio = folder / f"{language}-{len(selected):03d}.wav"
            subprocess.run(
                [
                    "ffmpeg",
                    "-nostdin",
                    "-v",
                    "error",
                    "-i",
                    str(raw),
                    "-ac",
                    "1",
                    "-ar",
                    "16000",
                    "-y",
                    str(audio),
                ],
                check=True,
            )
            raw.unlink()
            with wave.open(str(audio)) as signal:
                seconds = signal.getnframes() / signal.getframerate()
            selected.append((name, sentence_id, text, audio, seconds))
            sentence_ids.add(sentence_id)
            if len(selected) == count:
                return selected
    raise RuntimeError(
        f"Only {len(selected)} suitable public fixtures found for {language}."
    )


def aggregate(records):
    words_total = sum(i["words"] for i in records)
    chars_total = sum(i["chars"] for i in records)
    wav_seconds = sum(i["audio_seconds"] for i in records)
    wall_seconds = sum(i["wall_seconds"] for i in records)
    return {
        "clips": len(records),
        "words": words_total,
        "word_errors": sum(i["word_errors"] for i in records),
        "chars": chars_total,
        "char_errors": sum(i["char_errors"] for i in records),
        "wer": round(sum(i["word_errors"] for i in records) / words_total, 5),
        "cer": round(sum(i["char_errors"] for i in records) / chars_total, 5),
        "audio_seconds": round(wav_seconds, 3),
        "inference_seconds": round(wall_seconds, 3),
        "rtf": round(wall_seconds / wav_seconds, 5),
        "keyword_hits": sum(i["keyword_hit"] for i in records),
        "keyword_queries": len(records),
        "nonempty_hypotheses": sum(i["nonempty"] for i in records),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--count", type=int, default=12, choices=range(3, 31), metavar="3..30"
    )
    parser.add_argument("--model-path", type=Path)
    parser.add_argument("--model-repo", default=ASR_REPO)
    parser.add_argument("--revision", default="main")
    parser.add_argument("--languages", nargs="+", choices=CONFIGS, default=["kk", "ru"])
    parser.add_argument("--device", choices=["cpu", "cuda"], default="cpu")
    parser.add_argument(
        "--output", type=Path, default=Path(__file__).with_name("benchmark_asr.json")
    )
    args = parser.parse_args()
    from faster_whisper import WhisperModel
    from huggingface_hub import snapshot_download

    model_path = args.model_path or Path(
        snapshot_download(
            args.model_repo,
            allow_patterns=["*.bin", "*.txt", "*.json"],
            local_files_only=True,
        )
    )
    with tempfile.TemporaryDirectory(prefix="clipfind-public-asr-") as temp:
        folder = Path(temp)
        material = {
            lang: fixtures(lang, args.revision, args.count, folder)
            for lang in dict.fromkeys(args.languages)
        }
        compute = "int8" if args.device == "cpu" else "float16"
        model = WhisperModel(
            str(model_path),
            device=args.device,
            compute_type=compute,
            local_files_only=True,
            cpu_threads=6,
        )

        def predict(audio, lang):
            import numpy as np

            with wave.open(str(audio)) as signal:
                wav = (
                    np.frombuffer(
                        signal.readframes(signal.getnframes()), dtype="<i2"
                    ).astype(np.float32)
                    / 32768.0
                )
            segments, _ = model.transcribe(
                wav,
                language=lang,
                vad_filter=True,
                beam_size=3,
                condition_on_previous_text=False,
            )
            return " ".join(segment.text for segment in segments)

        warmup = "ru" if "ru" in material else next(iter(material))
        predict(material[warmup][0][3], warmup)  # separate warm-up, not timed
        groups = {}
        for lang, rows in material.items():
            measured = []
            for name, id, ref, audio, seconds in rows:
                start = perf_counter()
                hyp = predict(audio, lang)
                elapsed = perf_counter() - start
                a, b = words(hyp), words(ref)
                h, r = "".join(a), "".join(b)
                # One exact, deterministic, two-word query per clip; matches ASR correctness
                # only, not UI ranking, timestamps, or cross-recording retrieval.
                q = b[(len(b) - 2) // 2 : (len(b) - 2) // 2 + 2] if len(b) >= 2 else b
                keyword = any(
                    a[i : i + len(q)] == q for i in range(len(a) - len(q) + 1)
                )
                record = {
                    "sample": name,
                    "sentence": id,
                    "words": len(b),
                    "word_errors": distance(a, b),
                    "chars": len(r),
                    "char_errors": distance(h, r),
                    "audio_seconds": round(seconds, 4),
                    "wall_seconds": round(elapsed, 4),
                    "keyword_hit": keyword,
                    "nonempty": bool(a),
                }
                measured.append(record)
                print(
                    f"{lang} {len(measured)}/{len(rows)}: {seconds:.2f}s audio, {elapsed:.2f}s ASR",
                    flush=True,
                )
            groups[lang] = {"summary": aggregate(measured), "records": measured}
    report = {
        "title": "ClipFind ASR evaluation on a small public speech subset",
        "run_utc": datetime.now(timezone.utc).isoformat(),
        "dataset": "Google FLEURS public test recordings",
        "dataset_revision": args.revision,
        "dataset_url": DATASET,
        "license": "CC BY 4.0",
        "scope": "Read speech; no real interviews or mixed-language clips. First N archive files with distinct reference sentences per language; no randomization or claim of representativeness. No asserted independence from pretrained model data. Exact known language, not autodetect. RTF includes ASR and VAD after warm-up; excludes uploads, conversion and startup.",
        "model": args.model_repo,
        "model_snapshot": model_path.name,
        "runtime": {
            "faster_whisper": importlib.metadata.version("faster-whisper"),
            "ctranslate2": importlib.metadata.version("ctranslate2"),
            "device": args.device,
            "compute": compute,
            "cpu_threads": 6,
            "beam_size": 3,
            "vad_filter": True,
            "platform": platform.system(),
        },
        "test_seconds_by_language": groups,
    }
    args.output.write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(
        json.dumps({k: v["summary"] for k, v in groups.items()}, indent=2), flush=True
    )


if __name__ == "__main__":
    main()
