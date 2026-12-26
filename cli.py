"""Paired analysis of recorded predictions, execution results and usage."""
import argparse
from collections import Counter
import csv
from decimal import Decimal
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
MODELS = ("baseline", "qwen", "low", "max")


def need(condition, message):
    if not condition:
        raise ValueError(message)


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    need(rows, f"No rows in {path.name}")
    return rows


def pair(rows, left, right, label="label", weighted=False):
    need(left != right, "Choose two different predictions")
    counts = Counter()
    seen = set()
    for row in rows:
        if not weighted:
            need(row["id"] and row["id"] not in seen, "Missing or duplicate id")
            seen.add(row["id"])
        n = int(row["weight"]) if weighted else 1
        expected = row[label] if label else "1"
        need(n > 0 and {row[left], row[right], expected} <= {"0", "1"}, "Invalid label or weight")
        counts[row[left] == expected, row[right] == expected] += n
    need(counts, "No paired values")
    wins, losses = counts[False, True], counts[True, False]
    both = counts[True, True]
    return dict(n=sum(counts.values()), before=both+losses, after=both+wins,
                fixed=wins, broken=losses, net=wins-losses, both_wrong=counts[False, False])


def compare(rows, left, right):
    return {k: pair([r for r in rows if v is None or r["label"] == v], left, right)
            for k, v in (("all", None), ("positive", "1"), ("negative", "0"))}


def usage(rows, ids):
    out = {}
    need({r["effort"] for r in rows} == {"low", "max"}, "Unexpected effort")
    for effort in ("low", "max"):
        attempts = [r for r in rows if r["effort"] == effort]
        valid = [r for r in attempts if r["status"] == "completed"]
        need(Counter(r["id"] for r in valid) == Counter(ids), "Need one completed request per id")
        need(len({(r["id"], r["attempt"]) for r in attempts}) == len(attempts), "Duplicate request")
        need(all(r["id"] in ids and r["status"] in ("completed", "TimeoutError")
                 and 0 <= int(r["reasoning"]) <= int(r["output"]) for r in attempts), "Bad attempt")
        caps = {int(r["cap"]) for r in attempts}
        need(len(caps) == 1, "Different caps inside an effort")
        out[effort] = dict(requests=len(attempts), completed=len(valid),
                           timeouts=len(attempts)-len(valid), cap=caps.pop(),
                           **{k: sum(int(r[k]) for r in valid) for k in ("input", "output", "reasoning")},
                           estimate_usd=str(sum(Decimal(r["usd_estimate"]) for r in valid)),
                           uncertain_cap_usd=str(sum(Decimal(r["usd_uncertain_cap"]) for r in attempts)))
    return out


def products(rows):
    result = {}
    need(len(set(r["id"] for r in rows)) == len(rows), "Duplicate product row")
    need(Counter(r["product"] for r in rows) == Counter({r["product"]: 2 for r in rows}), "Unpaired")
    for col in ("vl_first", "vl_final", "qwen_first", "qwen_final", "low", "max"):
        need(all(r[col] in {"NA","0","1"} for r in rows), "Invalid prediction")
        valid = [r for r in rows if r[col] != "NA"]
        matched = [r for r in valid if r[col] == r["candidate"]]
        result[col] = dict(planned=len(rows), valid=len(valid), candidate_matches=len(matched),
                           both_descriptions=sum(n == 2 for n in Counter(r["product"] for r in matched).values()))
    return result


def load():
    pins = json.loads((DATA / "sources.json").read_bytes())
    need(set(pins) == {"corpus.csv","products.csv","reviews.csv","selected.csv","sql.csv","usage.csv"},
         "Unexpected data inventory")
    for name, digest in pins.items():
        need(hashlib.sha256((DATA / name).read_bytes()).hexdigest() == digest, "Changed input: "+name)
    return {Path(n).stem: read(DATA / n) for n in pins}


def summary(data):
    reviews, selected, corpus = (data[k] for k in ("reviews", "selected", "corpus"))
    links = {r["id"]: r["label"] for r in selected}
    overlap = [r for r in reviews if r["selected_id"]]
    need(all(links[r["selected_id"]] == r["label"] for r in overlap), "Inconsistent crosswalk")
    return {
        "random_reviews": {m: dict(n=len(reviews), correct=sum(r[m] == r["label"] for r in reviews),
                                  false_positive=sum(r[m]=="1" and r["label"]=="0" for r in reviews),
                                  false_negative=sum(r[m]=="0" and r["label"]=="1" for r in reviews))
                           for m in MODELS},
        "low_to_max": compare(reviews, "low", "max"),
        "qwen_to_max": compare(reviews, "qwen", "max"),
        "usage": usage(data["usage"], {r["id"] for r in reviews}),
        "selected_overlap": len(overlap),
        "selected_prompts": {m: pair(selected, m+"_base", m+"_enhanced") for m in MODELS},
        "corpus_baseline_to_qwen": {label: pair([r for r in corpus if r["label"] == label],
                                                "baseline", "qwen", weighted=True) for label in ("0", "1")},
        "sql": {s: {m: pair([r for r in data["sql"] if r["suite"] == s],
                            m+"_first", m+"_final", label=None) for m in MODELS}
                for s in ("standard", "boundary", "fault")},
        "product_candidates": products(data["products"]),
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--version", action="version", version="%(prog)s 0.1.0rc1")
    sub = p.add_subparsers(dest="action", required=True)
    sub.add_parser("summary")
    sub.add_parser("demo")
    q = sub.add_parser("compare")
    q.add_argument("before", choices=MODELS)
    q.add_argument("after", choices=MODELS)
    u = sub.add_parser("paired", help="audit a local UTF-8 CSV with id,label,before,after")
    u.add_argument("file", type=Path)
    args = p.parse_args()
    try:
        if args.action in ("paired", "demo"):
            f = args.file if args.action == "paired" else ROOT / "examples/synthetic.csv"
            result = pair(read(f), "before", "after")
        elif args.action == "compare":
            result = compare(load()["reviews"], args.before, args.after)
        else:
            result = summary(load())
    except (ValueError, KeyError, OSError, csv.Error) as exc:
        p.error(str(exc))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
