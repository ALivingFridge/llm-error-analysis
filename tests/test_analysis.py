import sys
from pathlib import Path
import json
import unittest
from collections import Counter

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import cli


class Analysis(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = cli.load()
        cls.report = cli.summary(cls.data)

    def test_snapshot(self):
        self.assertEqual(self.report, json.loads((cli.ROOT / "examples/summary.json").read_bytes()))

    def test_sampling(self):
        self.assertEqual(set(Counter((r["split"], r["label"]) for r in self.data["reviews"]).values()), {500})
        self.assertEqual(self.report["selected_overlap"], 6)
        self.assertEqual(sorted(Counter(r["stratum"] for r in self.data["selected"]).values()), [50]*3)

    def test_all_pairs_reverse(self):
        for left in cli.MODELS:
            for right in cli.MODELS:
                if left == right:
                    continue
                a = cli.compare(self.data["reviews"], left, right)
                b = cli.compare(self.data["reviews"], right, left)
                for k, row in a.items():
                    self.assertEqual(row["fixed"], b[k]["broken"])
                    self.assertEqual(row["net"], row["after"] - row["before"])
                self.assertEqual(a["all"]["net"], a["positive"]["net"] + a["negative"]["net"])

    def test_labels(self):
        self.assertEqual([r["correct"] for r in self.report["random_reviews"].values()],
                         [1838,1905,1946,1945])
        self.assertEqual(self.report["low_to_max"]["all"]["fixed"], 3)
        self.assertEqual(self.report["low_to_max"]["all"]["broken"], 4)
        self.assertEqual(self.report["qwen_to_max"]["negative"]["net"], 55)
        self.assertEqual(self.report["qwen_to_max"]["positive"]["net"], -15)

    def test_receipts(self):
        a, b = (self.report["usage"][k] for k in ("low", "max"))
        self.assertEqual((a["input"], b["input"]), (677259, 677259))
        self.assertEqual((a["reasoning"], b["reasoning"]), (866,101007))
        self.assertEqual((a["requests"], b["requests"], b["timeouts"]), (2000,2004,4))
        self.assertEqual((a["estimate_usd"], b["estimate_usd"], b["uncertain_cap_usd"]),
                         ("5.951786", "10.113106", "0.84322"))

    def test_retried_inputs(self):
        rows = self.data["usage"]
        ids = {r["id"] for r in rows}
        for bad in [rows[1:], rows + rows[:1]]:
            with self.assertRaises(ValueError):
                cli.usage(bad, ids)

    def test_selected(self):
        self.assertEqual([r["net"] for r in self.report["selected_prompts"].values()], [16,-5,1,0])

    def test_sql(self):
        s = self.report["sql"]
        self.assertEqual([s[group]["qwen"]["n"] for group in s], [44,12,6])
        self.assertEqual([(r["before"], r["after"]) for r in s["standard"].values()],
                         [(24,35),(37,40),(44,44),(44,44)])

    def test_products(self):
        p = self.report["product_candidates"]
        self.assertEqual((p["qwen_first"]["valid"], p["qwen_final"]["valid"]), (89,99))
        self.assertEqual(p["qwen_final"]["both_descriptions"],49)

    def test_weighted_corpus(self):
        neg, pos = self.report["corpus_baseline_to_qwen"].values()
        self.assertEqual((neg["net"], pos["net"], neg["n"] + pos["n"]), (-1472,3007,50000))

    def test_invalid_inputs(self):
        r = dict(id="1", label="0", before="0", after="1")
        for rows in ([], [r,r], [dict(r, after="2")], [dict(r, label="")]):
            with self.assertRaises(ValueError):
                cli.pair(rows, "before", "after")

    def test_demo(self):
        d = cli.read(cli.ROOT / "examples/synthetic.csv")
        self.assertEqual(cli.pair(d,"before","after")["net"], 1)
