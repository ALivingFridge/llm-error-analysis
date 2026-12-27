# LLM Error Analysis

[简体中文](README.zh-CN.md) · [Offline explorer](explore.html)

On the same 2,000 reviews, Qwen4 made 1,905 correct predictions and Astra Max
made 1,945. **The difference of 40 comes from 59 fixes and 19 regressions.**

The sample includes **1,000 reviews from the training split and 1,000 from the
test split**, with 500 positive and 500 negative examples from each. On the test
split alone, Qwen4 got 953 right and Max got 971, a difference of 18.

## Which predictions changed?

I paired the two predictions for each review by ID. A *fix* means Qwen4 was
wrong and Max was right. A *regression* means the reverse. Swapping the two
configurations swaps those counts.

| Split | Fixes | Regressions | Net |
| --- | ---: | ---: | ---: |
| Train | 32 | 10 | +22 |
| Test | 27 | 9 | +18 |
| Combined | 59 | 19 | +40 |

Grouping the same predictions by sentiment changes the picture. Max gained
55 correct predictions on negative reviews and lost 15 on positive reviews.

The [review table](data/reviews.csv) contains the labels and predictions
needed to verify these counts. The review text and prompts are private,
so the table alone cannot explain *why* a particular prediction changed.

<details>
<summary>Recount the two splits directly from reviews.csv</summary>

Run this from the repository root with Python 3.11 or later.

```sh
python3 -IB - <<'PY'
import csv

with open("data/reviews.csv", encoding="utf-8-sig", newline="") as f:
    rows = list(csv.DictReader(f))
for split in ("train", "test"):
    pairs = [(r["qwen"] == r["label"], r["max"] == r["label"])
             for r in rows if r["split"] == split]
    fixes = pairs.count((False, True))
    regressions = pairs.count((True, False))
    print(split, len(pairs), fixes, regressions, fixes - regressions)
PY
```

The columns are split, reviews, fixes, regressions and net change.

</details>

Download [explore.html](explore.html) and open it locally to compare GPT-OSS
20B, Qwen4, Astra Low and Astra Max in either direction. These names identify
the configurations in my records. I could not independently verify the serving
backends. The explorer and `compare` command report
the combined sample and the two sentiment classes. Use the snippet above
for the train/test breakdown. All commands below use Python 3.11 or later.

```sh
python3 -IB cli.py compare qwen max
python3 -IB cli.py compare low max
```

## Low and Max differed on seven reviews

Astra Low got 1,946 right. Max corrected three of Low's errors and introduced
four new ones. That leaves Low ahead by a single review in this sample. Whether the
ordering would hold on a different sample is an open question.

| Recorded usage | Low | Max |
| --- | ---: | ---: |
| Completed requests / all attempts | 2,000 / 2,000 | 2,000 / 2,004 |
| Output token limit per request | 512 | 4,096 |
| Output tokens on completed requests | 10,974 | 115,007 |
| Reasoning tokens included in output | 866 | 101,007 |
| Estimated cost of completed requests | $5.951786 | $10.113106 |

Each configuration used 677,259 input tokens across completed requests. The output limit changed
along with the reasoning setting, so this comparison cannot isolate either
effect. The estimates use historical rates. Four Max timeouts lack usage
receipts. The [usage table](data/usage.csv) lists a separate allowance of up
to $0.84322 for those attempts. The actual bill was not verified.

## Run a comparison on your own CSV

Give each row a unique `id` and three binary columns named `label`, `before` and
`after`. In the [four-row example](examples/synthetic.csv), two predictions
improve and one gets worse.

```sh
python3 -IB cli.py paired examples/synthetic.csv
```

<details>
<summary>Other tables, their denominators and development commands</summary>

- The full corpus has 50,000 reviews. In a targeted 150-review prompt study,
  changing the prompt fixed one Qwen4 prediction and broke six. Six reviews
  also occur in the 2,000-row sample. Keep the samples separate.
- GPT-OSS went from 24 to 35 correct on 44 standard SQL cases. Both Astra
  configurations started at 44/44, leaving no initial errors on which to
  estimate a repair rate. The 12 boundary cases and six seeded faults are separate.
- For 50 products with two descriptions each, Qwen4 produced 89 valid outputs
  on the first pass and 99 after retries. The valid outputs matched provisional
  labels. No human accuracy assessment is included.

```sh
python3 -IB cli.py summary
python3 -IB explore.py > local-view.html
python3 -IB -m unittest discover -s tests -v
```

Use a new filename for the generated view. The commands run locally using the
standard library. For an installed command, run `python3 -m pip install .` in a
virtual environment and use `error-recount`.

</details>

Experiments and analysis by **ALivingFridge**. The [methods](docs/methods.md)
document sample selection, recorded configurations and AI assistance with the
analysis tools.

[Data dictionary](data/README.md) · [Full results](examples/summary.json) · [Privacy](SECURITY.md) · [Contributing](CONTRIBUTING.md) · [MIT](LICENSE)
