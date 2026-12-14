import argparse
import csv
import json
from pathlib import Path
from statistics import mean
from threading import Event
from time import perf_counter

from moru.library import scan, search

ROOT = Path(__file__).resolve().parent


def evaluate(model, output):
    cancel = Event()
    docs = scan((ROOT / "examples",), {}, cancel)
    questions = json.loads((ROOT / "sample_queries.json").read_text(encoding="utf-8-sig"))
    fieldnames = ("mode", "query", "gold", "ranked", "recall_at_3", "reciprocal_rank", "ms", "outcome")
    with output.open("w", newline="", encoding="utf-8-sig") as stream:
        vectors = None
        if model:
            from moru.vectors import Vectors
            vectors = Vectors(model, None)
            vectors.sync(docs, cancel)
        writer = csv.DictWriter(stream, fieldnames)
        writer.writeheader()
        modes = ["keyword", "embedding", "hybrid"] if vectors else ["keyword"]
        for mode in modes:
            rows = []
            for item in questions:
                start = perf_counter()
                hits = [item.doc.path.name for item in search(docs.values(), item["query"], vectors, mode)]
                elapsed = (perf_counter() - start) * 1000
                gold = set(item["gold"])
                rr = next((1 / rank for rank, name in enumerate(hits, 1) if name in gold), 0)
                recall = len(gold.intersection(hits[:3])) / len(gold) if gold else None
                outcome = ("hit" if recall else "miss") if gold else ("false_candidate" if hits else "correct_empty")
                writer.writerow(dict(mode=mode, query=item["query"], gold=" | ".join(item["gold"]),
                                     ranked=" | ".join(hits), recall_at_3=recall, reciprocal_rank=rr if gold else "",
                                     ms=round(elapsed, 3), outcome=outcome))
                rows.append((recall, rr, elapsed, not hits, outcome))
            positives = [row for row in rows if row[0] is not None]
            negatives = [row for row in rows if row[0] is None]
            print(f"{mode:10s} Recall@3={mean(r[0] for r in positives):.3f}  MRR={mean(r[1] for r in positives):.3f}"
                  f"  mean={mean(r[2] for r in rows):.1f} ms  empty={sum(r[3] for r in negatives)}/{len(negatives)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", type=Path)
    parser.add_argument("--csv", type=Path, default=ROOT / "evaluation.csv")
    args = parser.parse_args()
    evaluate(args.model, args.csv)

