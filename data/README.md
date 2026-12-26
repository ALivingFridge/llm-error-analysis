# Data dictionary

All identifiers are local to these tables. Predictions are binary.
One means positive sentiment, query correctness or candidate conflict,
depending on the table. NA in the product table means no strict valid output.

| Table | Unit | Scope |
| --- | --- | --- |
| [reviews.csv](reviews.csv) | One review | Four predictions for 2,000 reviews. selected_id links the six overlaps |
| [usage.csv](usage.csv) | One request attempt | Join id to reviews. Keep effort and attempt together. Four timeouts have no receipt |
| [selected.csv](selected.csv) | One selected review | Three strata of 50, with basic and enhanced predictions |
| [corpus.csv](corpus.csv) | One split × label × prediction pattern | Sum weight to recover 50,000 reviews |
| [sql.csv](sql.csv) | One query case at one scale | first and final record agreement with the reference result |
| [products.csv](products.csv) | One description | Two per product. candidate is a provisional label. vl refers to Qwen3-VL |

The [source pins](sources.json) cover the six derived CSVs. For new paired data
use the independent paired command rather than editing the historical tables.
