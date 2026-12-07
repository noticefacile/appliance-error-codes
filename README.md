# Open appliance error codes

An open database of home appliance error codes (brand, appliance type, code, meaning, causes, recommended actions),
extracted from the user manuals indexed by [Notice Facile](https://www.notice-facile.com).
**Every row cites the notice page it comes from.** Licence: CC BY 4.0, attribution "Notice Facile, notice-facile.com".

## Content (first release, 7 December 2026)

- **15,010 rows**, **9,445 source notices**, 1,679 distinct (brand, appliance type, code) combinations.
- 9 brands: Electrolux (2,071), AEG (2,066), Whirlpool (1,975), Candy (1,949), Samsung (1,833), Bosch (1,817), Siemens (1,768), Beko (811), LG (720).
- 6 appliance types: washing machine (5,618), dishwasher (4,814), tumble dryer (1,688), air conditioner (1,086), oven (1,055), microwave oven (749).
- 12,840 rows have recommended actions and 4,422 have causes (empty when the notice does not state them).
- Files: `data/error_codes.csv`, `data/error_codes.json`; schema in [`SCHEMA.md`](SCHEMA.md); validator `python scripts/validate.py`.

Counts per brand are uneven (sampling capped at 600 notices per brand and appliance type, and the density of error-code
FAQs differs by brand). Siemens and Bosch air conditioners are nearly absent (2 and 22 rows).

## Method

1. Source: the French FAQ attached to our notices (question/answer pairs generated from the notice and stored in our database). Only notices of the 9 brands in the 6 appliance categories were considered.
2. Pairs that talk about errors/codes/faults and contain a code-like token were selected (about 16,000 notices; at most 600 per brand and type were kept).
3. An LLM (DeepSeek `deepseek-flash`, temperature 0, 8 notices per call, prompt in `scripts/extraction_prompt.txt`) extracted only the codes explicitly defined in the text, with a short English meaning, causes and actions.
4. Automatic filters: the code must appear in the source text, 8 characters at most, no multiple-code cells (`E01/E02`), no water hardness / settings codes (`H00`), no placeholder (`E-xx`) or non-informative meaning ("anomaly").
5. Only short facts are published (code and meaning, causes and actions in a few words), never long passages. Each row links to the full notice on notice-facile.com.

Total extraction cost: about 0.57 USD.

## Quality: manually measured error rate

30 rows drawn at random (seed fixed) were checked by hand against the source FAQ passage of the notice (`validation/manual_check_30.csv`):
**28 correct, 2 errors, i.e. 6.7% error rate** (95% Wilson interval about 2% to 21%, small sample).
The two errors: one meaning inferred from a procedure (the passage never defines the code), one non-informative meaning.

## Limitations

- **The check compares each row with the FAQ text stored for the notice, not with the original PDF.** That FAQ is itself machine-generated from the notice, so the real error rate relative to the PDF may be higher. Always check the original notice (link in each row) before acting on a code, especially for gas, electrical or safety-related repairs.
- The same code means different things on different ranges (E10, E20, E1 are very common and not universal).
- Rows come from notices of any language of the brand's catalogue, but the source text is French (`source_language = fr`); meaning, causes and actions are English summaries.
- A notice may be listed several times with the same code under different models; a code can have slightly different meanings across rows.
- Not exhaustive: a code appears only if one of our FAQ passages defines it.
- Manuals remain the property of their manufacturers. Notice Facile does not publish them here.

## Licence, citation, contact

CC BY 4.0, see `LICENSE` and `CITATION.cff`. Attribution: "Notice Facile, notice-facile.com" with a link to https://www.notice-facile.com.
Corrections: valentin@notice-facile.com (include the `source_url` and the code).
