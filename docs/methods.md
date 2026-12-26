# Study design and provenance

The archived course package used for extraction has SHA-256
`700aea5a267f441f69f57f1d9c227a91ab3d4d65bdbfe9b43967217e0f2f2d7b`.
The analysis code, explorer and tests were prepared with AI assistance.
The release contains derived numeric tables. It excludes review text,
image files, product descriptions, SQL statements, names, prompts, raw
responses, account records and provider identifiers for individual calls.

## What can be checked?

- The random set has 500 reviews in each train/test × positive/negative
  stratum. It is not an untouched test-only benchmark. Historical local
  predictions were reused. The export checked identifiers, review digests,
  historical predictions and labels against the 50,000-row table. For each
  Low/Max request it compared input digests and matched every valid prediction
  to its review. The released tables support arithmetic checks only.
- Local columns use GPT-OSS 20B for text and Qwen3-VL-30B-A3B-Instruct
  for images, alongside Qwen4-35B-A3B. Low and Max identify recorded
  GPT-6.3 Astra configurations. Backend identity is not independently certified.
- The targeted set selected 50 examples per stratum using a prior baseline.
  Selection depends on prior performance. Treat the prompt comparison as
  diagnostic. Its historical baseline improved 100 → 116, Qwen 135 → 130,
  Low 133 → 134 and Max 134 → 134. Six reviews also occur in the random set.
- For the 44 standard SQL cases, GPT-OSS went 24 → 35 and Qwen 37 → 40.
  Both Astra profiles started at 44/44. With zero initial errors their
  repair success conditional on an error is undefined. The 12 boundary
  cases and six seeded faults are separate. The fault starting point was
  intentionally wrong. A running query alone is insufficient.
- For Qwen4, 89 of 100 first outputs met the strict product format.
  The 89 matched their candidate labels. After retries 99 were valid and
  matched, covering both descriptions for 49 of 50 products. The chosen
  archive has no human-verified rows. This does not establish visual accuracy.
- Estimates retain the original per-request accounting. There is no live
  price lookup, independent invoice or cost comparison across providers.

## Scope of reuse

ALivingFridge independently ran the experiments and computed these statistics.
The code license does not grant rights to course materials, source datasets
or model outputs. Dataset selection cannot be reconstructed from anonymized
identifiers alone.
