from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter
import json, wave
import numpy as np
from benchmarks.benchmark_asr import fixtures, aggregate, words, distance
from local_fastconformer import segments


def main():
    base = json.loads(
        Path(__file__).with_name("benchmark_asr.json").read_text(encoding="utf-8-sig")
    )
    earlier = base["test_seconds_by_language"]["kk"]
    with TemporaryDirectory(prefix="clipfind-kk-product-") as d:
        rows = fixtures(
            "kk", base["dataset_revision"], len(earlier["records"]), Path(d)
        )
        assert [(nm, i, round(sec, 4)) for nm, i, _, _, sec in rows] == [
            (r["sample"], r["sentence"], r["audio_seconds"]) for r in earlier["records"]
        ]
        all_results = []
        for j, (name, id, phrase, file, secs) in enumerate(rows):
            with wave.open(str(file), "rb") as w:
                pcm = (
                    np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(
                        np.float32
                    )
                    / 32768.0
                )
            if j == 0:
                segments(pcm, secs)
            start = perf_counter()
            found = segments(pcm, secs)
            elapsed = perf_counter() - start
            a, b = words(" ".join(z["text"] for z in found)), words(phrase)
            h, r = "".join(a), "".join(b)
            q = b[(len(b) - 2) // 2 : (len(b) - 2) // 2 + 2]
            hit = any(a[i : i + len(q)] == q for i in range(len(a) - len(q) + 1))
            assert all(0 <= z["start"] < z["end"] <= secs + 0.01 for z in found)
            assert sorted(z["start"] for z in found) == [z["start"] for z in found]
            all_results.append(
                dict(
                    sample=name,
                    sentence=id,
                    words=len(b),
                    word_errors=distance(a, b),
                    chars=len(r),
                    char_errors=distance(h, r),
                    audio_seconds=round(secs, 4),
                    wall_seconds=round(elapsed, 4),
                    keyword_hit=hit,
                    nonempty=bool(a),
                    segments=len(found),
                )
            )
        summary = aggregate(all_results)
        data = {
            "title": "FastConformer in ClipFind (Kazakh VAD pipeline)",
            "dataset_url": base["dataset_url"],
            "dataset_revision": base["dataset_revision"],
            "scope": "Same 12 Kazakh FLEURS read-speech clips; production VAD segmentation and CPU CTC. ASR/VAD only, no upload or FFmpeg/source conversion time. CPU shared with other local benchmarks for this run; timing descriptive only. Not mixed, independent interview, or representative data.",
            "test_seconds_by_language": {
                "kk": {"summary": summary, "records": all_results}
            },
        }
        Path(__file__).with_name("benchmark_asr_fastconformer_app.json").write_text(
            json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        print(json.dumps(summary, ensure_ascii=False))


if __name__ == "__main__":
    main()
