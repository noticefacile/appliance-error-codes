# Open appliance error codes

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24956809.svg)](https://doi.org/10.5281/zenodo.24956809)

An open database of home appliance error codes (brand, appliance type, code, meaning, causes, recommended actions),
extracted from the user manuals indexed by [Notice Facile](https://www.notice-facile.com).
**Every row cites the notice page it comes from.** Licence: CC BY 4.0, attribution "Notice Facile, notice-facile.com".

## Content (release 2, 8 December 2026)

- **13,281 rows** (15,010 in the first release, 1,729 removed by the second pass), **8,809 source notices**, 1,449 distinct (brand, appliance type, code) combinations.
- 9 brands: AEG (1,904), Electrolux (1,864), Candy (1,788), Siemens (1,639), Samsung (1,616), Bosch (1,609), Whirlpool (1,438), Beko (777), LG (646).
- 6 appliance types: washing machine (5,062), dishwasher (4,345), tumble dryer (1,423), air conditioner (887), oven (876), microwave oven (688).
- 11,306 rows have recommended actions and 4,172 have causes (empty when the notice does not state them).
- New columns: `confidence` (second-pass score, 0.85 to 1.00) and `models` (models of the source notice).
- Files: `data/error_codes.csv`, `data/error_codes.json`; schema in [`SCHEMA.md`](SCHEMA.md); validator `python scripts/validate.py`.

Counts per brand are uneven (sampling capped at 600 notices per brand and appliance type, and the density of error-code
FAQs differs by brand). Siemens and Bosch air conditioners are nearly absent.

**Verify with your appliance's manual.** This is a convenience index, not a repair manual: always check the code in the
manual of your exact model (link in each row) before acting, especially for gas, electrical or safety-related work.

## Method (two passes plus rules)

1. Source: the French FAQ attached to our notices (question/answer pairs generated from the notice and stored in our database). Only notices of the 9 brands in the 6 appliance categories were considered.
2. **Pass 1, extraction.** Pairs that talk about errors/codes/faults and contain a code-like token were selected (about 16,000 notices; at most 600 per brand and type kept). An LLM (DeepSeek `deepseek-flash`, temperature 0, 8 notices per call, prompt in `scripts/extraction_prompt.txt`) extracted only the codes explicitly defined in the text, with a short English meaning, causes and actions. Automatic filters: the code must appear in the source text, 8 characters at most, no multiple-code cells, no settings codes, no placeholder or non-informative meaning. This gave 15,010 rows with a measured error rate of 6.7% (2 of 30, `validation/manual_check_30.csv`).
3. **Pass 2, verification** (`scripts/second_pass_verify.py`). A second LLM call (DeepSeek, temperature 0, one notice per call) re-reads every row against its source passage and answers strictly: does the passage state EXPLICITLY this meaning for THIS code (yes/no), with a confidence. Rows answered no, or yes with confidence below 85, were removed: meanings inferred from a procedure, vague meanings, things that are not error codes (programs, options, indicators), wrong or mixed-up codes. 15,010 rows became 13,881 (1,129 removed, of which 48 for lack of any verdict from the judge).
4. **Rules** (`scripts/post_filters.py`), removed 600 more rows (13,881 to 13,281), added after the manual checks showed what still slipped through: placeholder or bare-digit codes (`F#E#`, `8`), meanings that are only an instruction (`requires after-sales service`) or a reminder (`filter cleaning reminder`), purely generic meanings (`internal fault`), and rows whose passage defines the code only inside a range or family (`F01 to F24`, `codes of type i20/i30`).
5. Several meanings for the same code, brand and appliance type are kept on purpose when the sources differ (about 740 such combinations): read them with the `models` column and the `source_url`.
6. Only short facts are published (code and meaning, causes and actions in a few words), never long passages. Each row links to the full notice on notice-facile.com.

Cost: about 0.57 USD for pass 1, about 2.0 USD for pass 2 (DeepSeek).

## Quality: manually measured error rate

Each sample was drawn at random (fixed seed) and checked by hand against the source FAQ passage; the PDF of the notice was also checked when it has a text layer.

| sample | rows | errors | error rate | 95% Wilson interval |
|---|---|---|---|---|
| release 1 (`manual_check_30.csv`) | 30 | 2 | 6.7% | 1.9% to 21.3% |
| release 2, final data, sample 1 (`manual_check_50_v2.csv`) | 50 | 0 | 0% | 0% to 7.1% |
| release 2, final data, sample 2 (`manual_check_150_v3.csv`, no rule changed since sample 1) | 150 | 1 | 0.7% | 0.1% to 3.7% |
| **release 2, final data, cumulated** | **200** | **1** | **0.5%** | **0.09% to 2.8%** |

Development samples (`manual_check_dev_samples.csv`): sample A (50 rows, after pass 2 only) had 3 errors (a placeholder, a bare digit, a reminder); sample B (50 rows, after the first rules) had 2 errors (family or range statements). Each error led to a rule in step 4, so A and B are NOT valid estimates of the final data. Only the sample `C_final` was drawn after the last rule and was not used to design any rule.

Reading: 1 error in 200 randomly drawn rows of the final data, i.e. **0.5% (95% Wilson interval 0.09% to 2.8%)**. The point estimate is under 2%, but the upper bound of the interval is 2.8%: the sample is large enough to say the rate is very probably below 3%, not to prove it is below 2%. The single error (sample 2) is a meaning the passage only states with a hedge ("generally ... can signal"). One more borderline row was counted correct because it matches the FAQ text although that text is imprecise (counting it as an error gives 2/200, 1.0%, interval 0.3% to 3.6%). Before the rules, the measured rate was 4 to 6% (A: 3/50, B: 2/50); the rules target exactly those error types.

## Limitations

- **The check compares each row with the FAQ text stored for the notice, not systematically with the original PDF.** That FAQ is itself machine-generated from the notice. For the 200 final-sample rows, the PDF was searched: 133 notices are scans without text layer (not checkable), 35 PDFs confirmed the code and meaning, 32 did not contain the code in their extracted text (inconclusive). No contradiction was found, but the real error rate relative to the PDF may be higher than relative to the FAQ.
- The second pass is an LLM judging an LLM's work from the same passage: correlated mistakes are possible (the judge accepts an imprecise meaning that the passage states loosely).
- The same code means different things on different ranges (E10, E20, E1 are very common and not universal).
- Some meanings are stated in the passage as an example or with "generally"; they are kept when the passage ties the meaning to that code.
- Rows come from notices of any language of the brand's catalogue, but the source text is French (`source_language = fr`); meaning, causes and actions are English summaries.
- A notice may be listed several times with the same code under different models; a code can have slightly different meanings across rows.
- Not exhaustive: a code appears only if one of our FAQ passages defines it.
- Manuals remain the property of their manufacturers. Notice Facile does not publish them here.

## Licence, citation, contact

CC BY 4.0, see `LICENSE` and `CITATION.cff`. Attribution: "Notice Facile, notice-facile.com" with a link to https://www.notice-facile.com.
Corrections: valentin@notice-facile.com (include the `source_url` and the code).

### How to cite

Notice Facile (2026). *Open appliance error codes database* (version 2.0.0) [Data set]. Zenodo. https://doi.org/10.5281/zenodo.24956809

This DOI always points to the latest version; the DOI of version 2.0.0 is https://doi.org/10.5281/zenodo.24956810.
