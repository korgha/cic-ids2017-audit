# CIC-IDS2017 audit: do articles use the corrected versions?

Author: Nazar Shynggys, International Information Technology University (Almaty, Kazakhstan)

Data and code for the article "Corrections are published, so what next: do articles keep using the flawed version of the CIC-IDS2017 dataset?"

## Files

| Path | Content |
|---|---|
| `data/frame.csv` | 12,348 articles from 2023–2026 that mention CIC-IDS2017, retrieved from OpenAlex on 29 December 2026 |
| `data/sample_coded.csv` | Random sample of 500 articles: text status and final codes |
| `data/agreement_50.csv` | 50 randomly chosen articles: codes of both language models, all decisions of the author and the final codes |
| `data/flow.json` | Counts for each selection stage |
| `CODING_SCHEME.md` | Rules for every code |
| `code/collect.ipynb` | Colab notebook: search, exclusions, random sample, open full texts |
| `code/analysis.py` | Recalculates all tables and figures from `data/` |
| `results/` | Output of `analysis.py` |

## Data sources

| Source | What it gives | Terms |
|---|---|---|
| [OpenAlex](https://openalex.org) | Articles that mention the dataset, their metadata and reference lists | CC0 |
| Open full texts from publishers, repositories and OpenAlex | Sections on data and preprocessing, used for coding | Only legally open copies were read. They are not distributed here |
| [Engelen et al., 2021](https://doi.org/10.1109/SPW53761.2021.00009), [Liu et al., 2022](https://doi.org/10.1109/CNS56114.2022.9947235) and the other error reports listed in `CODING_SCHEME.md` | Description of the errors and of the corrected versions | Cited |
| numpy, pandas, SciPy, statsmodels, matplotlib | Calculations and figures | BSD-type licences, matplotlib under its own PSF-based licence |

## How to repeat the calculation

```
pip install numpy pandas scipy statsmodels matplotlib
python code/analysis.py
```

The collection notebook needs a free OpenAlex API key, stored in the environment variable or Colab secret `OPENALEX_API_KEY`. A repeated search returns different counts, because OpenAlex is updated.

## Who coded the articles

- The language model Claude Opus 5.6 (Anthropic) coded all 363 texts from passages selected by a program.
- The language model ChatGPT (OpenAI, free version, December 2026) independently coded 50 randomly chosen articles.
- The author decided on 23 articles: 20 on which the models disagreed and 3 more with signs of a corrected version. In `sample_coded.csv` they have `decided_by = author`.
- In `agreement_50.csv`, `author_first_decision` is the author's first answer, given without seeing the codes of the models. `eligible_final` and `version_final` are the codes after a second look at the text; seven answers changed.
- The author also checked by hand the 30 articles on which both models agreed. The check was made in two passes, because in the first pass the question about original experiments was misunderstood. `author_pass1_*` holds the first pass, `author_pass1_after_question` the 12 answers given after a clarifying question, and `author_pass2_*` the second pass.
- Agreement of the second pass with the models is low: 17 of 30 on eligibility (kappa 0.20). With the first decisions on the 20 disputed articles, the author's decisions fully matched the first model in 26 of 50 articles. All values are in `results/human_agreement.csv`.
- The final codes were not changed after this check. The first model compared the 13 disagreements on eligibility with the text; there was no second human coder.
- The other codes were not checked by a human.

## Notes

- Full texts are not distributed. `quote` holds a short extract (up to 12 words) that supports the code.
- The list evaluates the practice of the field, not individual authors.
- OpenAlex metadata are released under CC0.
