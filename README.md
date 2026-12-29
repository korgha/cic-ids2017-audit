# CIC-IDS2017 audit: do articles use the corrected versions?

Author: Nazar Shynggys, International Information Technology University (Almaty, Kazakhstan)

Data and code for the article "Corrections are published, so what next: do articles keep using the flawed version of the CIC-IDS2017 dataset?"

## Files

| Path | Content |
|---|---|
| `data/frame.csv` | 12,348 articles from 2023–2026 that mention CIC-IDS2017, retrieved from OpenAlex on 29 December 2026 |
| `data/sample_coded.csv` | Random sample of 500 articles: text status and final codes |
| `data/agreement_50.csv` | 50 randomly chosen articles: codes of both language models, the author's decisions and the final codes |
| `data/flow.json` | Counts for each selection stage |
| `CODING_SCHEME.md` | Rules for every code |
| `code/collect.ipynb` | Colab notebook: search, exclusions, random sample, open full texts |
| `code/analysis.py` | Recalculates all tables and figures from `data/` |
| `results/` | Output of `analysis.py` |

## How to repeat the calculation

```
pip install numpy pandas scipy statsmodels matplotlib
python code/analysis.py
```

The collection notebook needs a free OpenAlex API key, stored in the environment variable or Colab secret `OPENALEX_API_KEY`. A repeated search returns different counts, because OpenAlex is updated.

## Who coded the articles

- The language model Claude (Anthropic) coded all 363 texts from passages selected by a program.
- The language model ChatGPT (OpenAI, basic version) independently coded 50 randomly chosen articles.
- The author decided on 23 articles: 20 on which the models disagreed and 3 more with signs of a corrected version. In `sample_coded.csv` they have `decided_by = author`.
- In `agreement_50.csv`, `author_first_decision` is the author's first answer, given without seeing the codes of the models. `eligible_final` and `version_final` are the codes after a second look at the text; seven answers changed.
- The other codes were not checked by a human.

## Notes

- Full texts are not distributed. `quote` holds a short extract (up to 12 words) that supports the code.
- The list evaluates the practice of the field, not individual authors.
- OpenAlex metadata are released under CC0.
