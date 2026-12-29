"""Small, hand-labeled text retrieval smoke test. No speech recognition or audio."""

from pathlib import Path
from time import perf_counter
import json
from clip_search import search, clear_search_cache, semantic_ready

TEXTS = [
    "Из-за доставки стало дороже.",  # 0
    "На трёх вокзалах стояли люди.",  # 1
    "Мектепте жаңа кітаптар бар.",  # 2
    "We visited the school yesterday.",  # 3
    "Доставка курьером будет завтра.",  # 4
    "Осы тоқсанда баға төмендеді.",  # 5
    "Люди сыграли в шахматы.",  # 6
    "В банке открыли новые отделения.",  # 7
    "Бала кітаптарда жаңа тапсырма көрді.",  # 8
    "The fuel ran out halfway through the trip.",  # 9
    "Мектепте обсуждали размер бюджета.",  # 10
    "Если проезд перекроют, нужно ехать по другой дороге.",  # 11
    "The librarian helped us find a novel.",  # 12
    "Ауданда жаңа емхана ашылды.",  # 13
    "На встрече участники согласовали новую схему оплаты.",  # 14
    "Children study in quiet classrooms.",  # 15
]
CASES = [
    ("почему выросла цена", "ru", 0, "semantic"),
    ("баға неге өсті", "kk", 0, "semantic"),
    ("зачем люди стоят на вокзале", "ru", 1, "semantic"),
    ("Why did the vehicle stop before it arrived?", "en", 9, "semantic"),
    ("қалада жаңа медициналық мекеме бар ма", "kk", 13, "semantic"),
    ("what happens if the road is blocked", "en", 11, "semantic"),
    ("Мектепте жаңа кітаптар бар", "kk", 2, "exact"),
    ("We visited the school", "en", 3, "exact"),
    ("На встрече участники", "ru", 14, "exact"),
    ("шахматами", "ru", 6, "forms"),
    ("по отделениям банка", "ru", 7, "forms"),
    ("у курьеров", "ru", 4, "forms"),
    ("мектеп бюджетін", "mixed", 10, "forms"),
    ("кітап", "kk", 8, "forms"),
    ("child studying", "en", 15, "forms"),
]


def benchmark():
    rows = [{"text": x} for x in TEXTS]
    modes = ["exact", "forms"] + (["semantic"] if semantic_ready() else [])
    clear_search_cache()
    metrics = {}
    for mode in modes:
        summary = {
            "hits1": 0,
            "hits3": 0,
            "cases": len(CASES),
            "by_target_type": {},
            "details": [],
        }
        for q, lang, answer, target_type in CASES:
            t = perf_counter()
            results = search(rows, q, mode, lang, 3)
            ms = round((perf_counter() - t) * 1000, 3)
            indices = [it["index"] for it in results]
            hit1 = bool(indices and answer == indices[0])
            hit3 = answer in indices
            group = summary["by_target_type"].setdefault(
                target_type, {"hits1": 0, "hits3": 0, "cases": 0}
            )
            summary["hits1"] += hit1
            summary["hits3"] += hit3
            group["hits1"] += hit1
            group["hits3"] += hit3
            group["cases"] += 1
            summary["details"].append(
                {
                    "query": q,
                    "lang": lang,
                    "expected": answer,
                    "indices": indices,
                    "ms": ms,
                }
            )
        metrics[mode] = summary
    report = {
        "scope": "Manually constructed 16 text passages and 15 query/target pairs; not ASR accuracy, production data or proof of generalization. A given query can have additional plausible results.",
        "passages": len(TEXTS),
        "metrics": metrics,
    }
    Path(__file__).with_name("benchmark_clip_search.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(
        json.dumps(
            {
                m: {k: v for k, v in x.items() if k != "details"}
                for m, x in metrics.items()
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    benchmark()
