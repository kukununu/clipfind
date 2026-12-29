"""Compare local FastConformer CTC with a prior ClipFind benchmark on exact public clips."""

import argparse, importlib.metadata, json, os, tempfile, wave
from datetime import datetime, timezone
from pathlib import Path
from time import perf_counter
import numpy as np
import onnxruntime as ort
import onnx_asr
from benchmarks.benchmark_asr import fixtures, words, distance, aggregate

REPO = "OpenVoiceOS/stt_kk_ru_fastconformer_hybrid_large_onnx"
REV = "489c2d5b5671509737c64b44ee6b2a2b7d619558"


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument(
        "--baseline", type=Path, default=Path(__file__).with_name("benchmark_asr.json")
    )
    ap.add_argument(
        "--output",
        type=Path,
        default=Path(__file__).with_name("benchmark_asr_fastconformer.json"),
    )
    ap.add_argument("--model-path", type=Path)
    ap.add_argument(
        "--languages", nargs="+", choices=["kk", "ru"], default=["kk", "ru"]
    )
    args = ap.parse_args()
    base = json.loads(args.baseline.read_text(encoding="utf-8"))
    model_path = args.model_path or (
        Path(os.getenv("HF_HOME", Path.home() / ".cache" / "huggingface"))
        / "hub"
        / "models--OpenVoiceOS--stt_kk_ru_fastconformer_hybrid_large_onnx"
        / "snapshots"
        / REV
    )
    if not all(
        (model_path / i).is_file() for i in ("model.onnx", "vocab.txt", "config.json")
    ):
        raise RuntimeError(
            "Local model weights, vocab or config missing; pass --model-path."
        )
    opts = ort.SessionOptions()
    opts.intra_op_num_threads = 6
    model = onnx_asr.load_model(
        path=model_path, providers=["CPUExecutionProvider"], sess_options=opts
    )

    def predict(path):
        with wave.open(str(path)) as wav:
            audio = (
                np.frombuffer(wav.readframes(wav.getnframes()), dtype="<i2").astype(
                    np.float32
                )
                / 32768.0
            )
        return model.recognize(audio, sample_rate=16000)

    reports = {}
    exact = {}
    with tempfile.TemporaryDirectory(prefix="clipfind-public-asr-") as temp:
        folder = Path(temp)
        for lang in dict.fromkeys(args.languages):
            earlier = base["test_seconds_by_language"][lang]
            rows = fixtures(
                lang, base["dataset_revision"], len(earlier["records"]), folder
            )
            expected = [
                (i["sample"], i["sentence"], i["audio_seconds"])
                for i in earlier["records"]
            ]
            actual = [(name, id, round(seconds, 4)) for name, id, _, _, seconds in rows]
            if actual != expected:
                raise RuntimeError(
                    f"{lang}: clips differ from original Turbo benchmark."
                )
            exact[lang] = True
            predict(rows[0][3])
            results = []
            for name, id, ref, audio, seconds in rows:
                start = perf_counter()
                hyp = predict(audio)
                elapsed = perf_counter() - start
                a, b = words(hyp), words(ref)
                h, r = "".join(a), "".join(b)
                q = b[(len(b) - 2) // 2 : (len(b) - 2) // 2 + 2] if len(b) >= 2 else b
                hit = any(a[i : i + len(q)] == q for i in range(len(a) - len(q) + 1))
                results.append(
                    {
                        "sample": name,
                        "sentence": id,
                        "words": len(b),
                        "word_errors": distance(a, b),
                        "chars": len(r),
                        "char_errors": distance(h, r),
                        "audio_seconds": round(seconds, 4),
                        "wall_seconds": round(elapsed, 4),
                        "keyword_hit": hit,
                        "nonempty": bool(a),
                    }
                )
                print(
                    f"{lang} {len(results)}/{len(rows)}: {seconds:.2f}s audio, {elapsed:.2f}s ASR",
                    flush=True,
                )
            reports[lang] = {"summary": aggregate(results), "records": results}
    result = {
        "title": "ClipFind: local FastConformer CTC on exactly the Turbo public test clips",
        "run_utc": datetime.now(timezone.utc).isoformat(),
        "dataset": base["dataset"],
        "dataset_url": base["dataset_url"],
        "dataset_revision": base["dataset_revision"],
        "license": base["license"],
        "model": REPO,
        "model_snapshot": model_path.name,
        "provenance": "OpenVoiceOS ONNX export of NVIDIA stt_kk_ru_fastconformer_hybrid_large; CTC branch.",
        "training_overlap": "NVIDIA lists KSC2 as training material. This test uses FLEURS, not KSC2, but overlap with any model training data was not independently ruled out.",
        "scope": "Deterministic small human read-speech subset; no production interviews or code-switching. Exact same FLEURS audio and text references as prior Turbo; no VAD, Auto language implicit in bilingual model and greedy CTC; Whisper given known language, VAD+beam=3.",
        "runtime": {
            "onnxruntime": ort.__version__,
            "onnx_asr": importlib.metadata.version("onnx-asr"),
            "device": "cpu",
            "compute": "FP32 ONNX",
            "cpu_threads": 6,
            "decode": "greedy CTC",
            "vad_filter": False,
            "language_hint": False,
        },
        "exact_reference_set_match": exact,
        "test_seconds_by_language": reports,
    }
    args.output.write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(
        json.dumps({k: v["summary"] for k, v in reports.items()}, indent=2), flush=True
    )


if __name__ == "__main__":
    main()
