# Schema

Files: `data/error_codes.csv` (UTF-8, comma separated, header row) and `data/error_codes.json` (same rows as a JSON array of objects).
One row = one error code defined in one Notice Facile notice (one source notice, one code).

| column | type | description |
|---|---|---|
| `brand` | string | Brand: Bosch, Siemens, Samsung, LG, Whirlpool, Electrolux, AEG, Candy, Beko |
| `appliance_type` | enum | `washing machine`, `dishwasher`, `tumble dryer`, `oven`, `microwave oven`, `air conditioner` |
| `model` | string | Model name(s) of the source notice as listed on notice-facile.com |
| `code` | string | Error code exactly as displayed (e.g. `E15`, `E:22`, `4C`, `i20`), 8 characters at most. Never a list of codes |
| `meaning` | string | What the code means, as stated in the notice (English, 12 words at most as requested from the model, validated at 160 characters) |
| `causes` | string | Causes stated in the notice; empty when the notice does not state any |
| `recommended_actions` | string | Actions recommended by the notice; empty when the notice does not state any |
| `source_url` | URL | Page of the source notice on notice-facile.com (`/notice/<id>/<slug>`; the site redirects to the canonical slug) |
| `source_language` | string | Language of the source text (`fr`) |
| `confidence` | number | Confidence (0.85 to 1.00) given by the second-pass check that the passage explicitly states this meaning for this code. Rows below 0.85 were removed. It is a model score, not a probability of correctness |
| `models` | string | Model(s) of the source notice, as listed on notice-facile.com. Use it to tell apart the meanings of the same code on different ranges |

Rules enforced by `scripts/validate.py`: required columns non empty, known appliance type, valid source URL,
code of 8 characters at most, `confidence` between 0.85 and 1, `models` non empty, short fact fields, no duplicate (source URL, code), JSON identical to CSV.

The same code can have different meanings for different brands, product ranges and even models (E10 or E20 do not mean the same
on every machine): always read a row together with its `brand`, `model` and `source_url`.
