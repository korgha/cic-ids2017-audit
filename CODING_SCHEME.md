# Coding scheme

| Column | Values |
|---|---|
| `text_status` | `ok`: full text read; `closed`: no open copy; `download_failed`; `unreadable` |
| `eligible` | 1: the article contains original experiments on CIC-IDS2017; 0: the dataset is only mentioned (review, results of others, plans, experiments on another dataset) |
| `version` | `C`: published corrected version; `S`: the authors' own correction; `R`: re-extracted features or a derived dataset with no claim of correction; `O`: original version; `U`: cannot be determined |
| `which_fix` | For `C`: which corrected version |
| `cites_errors` | 1: the reference list contains at least one of the five error reports |
| `acknowledges` | 1: errors in labels or flow construction are stated explicitly in the text |
| `preprocessing` | 0: not described; 1: described in part; 2: cleaning, scaling or encoding, and data splitting are described concretely |
| `decided_by` | `model` or `author` |
| `disputed` | Articles whose code can be contested; used in the sensitivity calculation |

## When code O is assigned

At least one concrete sign of the original version is required:

- a link to the dataset page or to a copy of it (UNB, Kaggle);
- the names of the original files;
- the number of records in the original dataset (2,830,743; about 2.8–3.1 million);
- a description of the ready-made CSV files with CICFlowMeter features;
- added during coding: record counts of individual original classes (2,273,097 or 2,271,320 benign, 230,124 DoS Hulk);
- added during coding: column names of the original CSV files (Total Fwd Packets, Total Backward Packets, Total Length of Fwd Packets).

The dataset name alone gives code U.

## Error reports

1. Engelen et al., 2021, doi:10.1109/SPW53761.2021.00009
2. Rosay et al., 2021, doi:10.1145/3486622.3493973
3. Rosay et al., 2022, doi:10.5220/0010774000003120
4. Liu et al., 2022, doi:10.1109/CNS56114.2022.9947235
5. Lanvin et al., 2023, doi:10.1007/978-3-031-31108-6_2
