# LLM Error Analysis

**Author and maintainer · ALivingFridge**

I independently prepared the data, ran the experiments and computed the paired error and token usage comparisons.

[简体中文](README.zh-CN.md) · [Offline explorer](explore.html) · [Method and caveats](docs/methods.md) · [Full results](examples/summary.json)

**A gain of 40 correct reviews hides 59 fixes and 19 regressions.** Recount
which predictions changed across four recorded configurations. The package
includes paired sentiment, prompt revisions, query correctness and strict
product-output checks. It never calls a model.

## Same 2,000 reviews, different mistakes

| Recorded configuration | Correct | Negative reviews misclassified | Positive reviews misclassified |
| --- | ---: | ---: | ---: |
| GPT-OSS 20B | 1,838 | 22 | 140 |
| Qwen4 | 1,905 | 82 | 13 |
| Astra Low | 1,946 | 28 | 26 |
| Astra Max | 1,945 | 27 | 28 |

Moving from Qwen4 to Max gained 55 correct negative predictions and lost 15
correct positive predictions. Switching Low to Max fixed three reviews and
broke four. Open [explore.html](explore.html) locally after download to select
either direction. The page bundles counts only.

## Reproduce the comparison

Use Python 3.11+ from the project root. No third-party runtime packages are needed.

```sh
python3 -IB cli.py compare qwen max
python3 -IB cli.py compare low max
python3 -IB cli.py summary
```

| Profile | Valid responses | Requests | Output cap | Output tokens | Included reasoning tokens | Historical estimate |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Low | 2,000 | 2,000 | 512 | 10,974 | 866 | USD 5.951786 |
| Max | 2,000 | 2,004 | 4,096 | 115,007 | 101,007 | USD 10.113106 |

Both profiles recorded 677,259 input tokens on completed requests. The
reasoning total rose 116.64-fold while the estimate rose about 1.70-fold.
Four Max timeouts have no usage receipt and carry a separate historical
uncertainty allowance of up to USD 0.84322. These are estimates, not invoices.
The output caps also changed. This single comparison cannot isolate the
effect of reasoning effort.

## Try your own predictions

```sh
python3 -IB cli.py paired examples/synthetic.csv
python3 -IB explore.py > local-view.html
python3 -IB -m unittest discover -s tests -v
```

Use a UTF-8 CSV with one unique id and binary label, before and after fields
per row. The four synthetic rows yield two fixes and one regression. Install
with `python3 -m pip install .` for the `error-recount` command. Installation
may need to download build tools.

The [data dictionary](data/README.md) separates the full 50,000 reviews,
the random 2,000 and the deliberately selected 150. Do not pool them.
[Study scope](docs/methods.md) · [Contribute](CONTRIBUTING.md) · [Privacy](SECURITY.md) · [Code license](LICENSE)
