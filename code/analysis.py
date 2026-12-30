"""Recalculates every number, table and figure of the article from the files in ../data.

Run:  python analysis.py      (needs numpy, pandas, scipy, statsmodels, matplotlib)
Results are written to ../results.
"""
import math
import warnings
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy.stats import fisher_exact, norm

SEED, YEARS = 20261229, [2023, 2024, 2025, 2026]
HERE = Path(__file__).resolve().parent
DATA, OUT = HERE.parent / "data", HERE.parent / "results"
OUT.mkdir(exist_ok=True)


# ---------- statistics ----------
def wilson(k, n):
    """95% Wilson interval."""
    if n == 0:
        return np.nan, np.nan
    z = norm.ppf(0.975)
    p, d = k / n, 1 + z * z / n
    mid = (p + z * z / (2 * n)) / d
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(0.0, mid - half), min(1.0, mid + half)


def share(k, n, label):
    lo, hi = wilson(int(k), int(n))
    return {"indicator": label, "k": int(k), "n": int(n), "share": k / n if n else np.nan, "ci_low": lo, "ci_high": hi}


def cochran_armitage(x, n, t):
    x, n, t = (np.asarray(v, float) for v in (x, n, t))
    N, p = n.sum(), x.sum() / n.sum()
    var = p * (1 - p) * ((n * t ** 2).sum() - (n * t).sum() ** 2 / N)
    z = (t * (x - n * p)).sum() / math.sqrt(var)
    return z, 2 * norm.sf(abs(z))


def permutation_p(y, t, reps=20000):
    y, t = np.asarray(y, int), np.asarray(t, float)
    k = int(y.sum())
    rng, obs, mu = np.random.default_rng(SEED), t[y == 1].sum(), k * t.mean()
    sims = np.array([rng.choice(t, k, replace=False).sum() for _ in range(reps)])
    return (1 + (np.abs(sims - mu) >= abs(obs - mu) - 1e-9).sum()) / (reps + 1)


def odds_per_year(y, t):
    y, t = np.asarray(y, float), np.asarray(t, float)
    if y.sum() < 5:                       # too few events for a regression
        return np.nan, np.nan, np.nan
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        m = sm.Logit(y, sm.add_constant(t - t.mean())).fit(disp=0)
    lo, hi = m.conf_int()[1]
    return tuple(np.exp([m.params[1], lo, hi]))


def by_year(d, col):
    rows = []
    for y in YEARS:
        g = d.loc[d["year"] == y, col].astype(int)
        rows.append({"year": y, **share(g.sum(), len(g), col)})
    return pd.DataFrame(rows)


def trend(d, col, label):
    q = by_year(d, col)
    q = q[q["n"] > 0]
    z, p = cochran_armitage(q["k"], q["n"], q["year"])
    o = odds_per_year(d[col].astype(int), d["year"])
    return {"test": label, "k": int(d[col].sum()), "n": len(d), "z": z, "p_asymptotic": p,
            "p_permutation": permutation_p(d[col].astype(int), d["year"]),
            "odds_ratio_per_year": o[0], "or_low": o[1], "or_high": o[2]}


def kappa(a, b):
    a, b = np.asarray(a), np.asarray(b)
    po = (a == b).mean()
    pe = sum((a == c).mean() * (b == c).mean() for c in set(a) | set(b))
    return po, (np.nan if pe == 1 else (po - pe) / (1 - pe))


def kappa_ci(a, b, reps=5000):
    a, b = np.asarray(a), np.asarray(b)
    rng, ks = np.random.default_rng(SEED), []
    for _ in range(reps):
        i = rng.integers(0, len(a), len(a))
        ks.append(kappa(a[i], b[i])[1])
    ks = np.array(ks, float)
    ks = ks[~np.isnan(ks)]
    return (np.nan, np.nan) if len(ks) < 100 else tuple(np.percentile(ks, [2.5, 97.5]))


# ---------- data ----------
frame = pd.read_csv(DATA / "frame.csv").sort_values("rank")
coded = pd.read_csv(DATA / "sample_coded.csv").sort_values("rank")
elig = coded[coded["eligible"] == 1].copy()
elig["corrected"] = elig["version"] == "C"
elig["cites"] = elig["cites_errors"] == 1
elig["names"] = elig["acknowledges"] == 1
refs = frame[frame["has_refs"]].copy()
N = len(elig)

# ---------- shares ----------
rows = [share((elig["version"] == v).sum(), N, f"version {v}") for v in "CSROU"]
rows += [share(elig["cites"].sum(), N, "cites an error report"),
         share((elig["cites"] | elig["corrected"]).sum(), N, "corrected version or citation"),
         share(elig["names"].sum(), N, "errors named in the text"),
         share((elig["cites"] & (elig["version"] == "O")).sum(), N, "original version despite citation"),
         share((elig["preprocessing"] == 2).sum(), N, "preprocessing can be repeated"),
         share(elig["corrected"].sum(), (elig["version"] != "U").sum(), "corrected, determined versions only")]
shares = pd.DataFrame(rows)

d1 = elig["disputed"].fillna("")
rows = [share(elig["corrected"].sum(), N, "main calculation"),
        share((elig["corrected"] | (d1 == "CNS-2022 column names")).sum(), N, "article with CNS-2022 column names counted"),
        share(elig["corrected"].sum(), (elig["version"] != "U").sum(), "only articles with a determined version"),
        share(elig["version"].isin(["C", "U"]).sum(), N, "all articles with code U counted")]
sensitivity = pd.DataFrame(rows)

# ---------- years and trends ----------
years = pd.concat([by_year(elig, "corrected").assign(series="corrected version, sample"),
                   by_year(elig, "cites").assign(series="cites an error report, sample"),
                   by_year(refs, "cites_any").assign(series="cites an error report, all retrieved")])
trends = pd.DataFrame([
    trend(elig, "corrected", "corrected version, sample"),
    trend(elig, "cites", "cites an error report, sample (main test of H2)"),
    trend(refs, "cites_any", "cites an error report, all retrieved"),
    trend(refs, "cites_narrow", "only Engelen 2021 and Liu 2022"),
    trend(refs[~refs["own_team"]], "cites_any", "without authors of the error reports"),
    trend(refs[refs["year"] < 2026], "cites_any", "without 2026"),
    trend(refs[~refs["is_preprint"]], "cites_any", "without preprints (added after seeing the data)")])

# ---------- other checks ----------
o, c = refs.loc[refs["is_oa"], "cites_any"], refs.loc[~refs["is_oa"], "cites_any"]
p_open = fisher_exact([[o.sum(), (~o).sum()], [c.sum(), (~c).sum()]])[1]
pre = refs[(refs["year"] == 2026)]
other = pd.DataFrame([share(o.sum(), len(o), f"open articles citing (Fisher p = {p_open:.3f})"),
                      share(c.sum(), len(c), "closed articles citing"),
                      share(pre.loc[pre["is_preprint"], "cites_any"].sum(), pre["is_preprint"].sum(), "preprints of 2026 citing"),
                      share(pre.loc[~pre["is_preprint"], "cites_any"].sum(), (~pre["is_preprint"]).sum(), "other publications of 2026 citing")])
chk = elig.merge(frame[["id", "cites_any"]], on="id")
matched = int((chk["cites"] == chk["cites_any"]).sum())

# ---------- agreement of the two models ----------
a50 = pd.read_csv(DATA / "agreement_50.csv")
both = a50[(a50["eligible_claude"] == 1) & (a50["eligible_chatgpt"] == 1)]
agreement = []
for field, q in (("eligible", a50), ("version", both), ("acknowledges", both)):
    x, y = q[f"{field}_claude"].astype(str), q[f"{field}_chatgpt"].astype(str)
    po, k = kappa(x, y)
    lo, hi = kappa_ci(x, y)
    agreement.append({"attribute": field, "matched": int((x.values == y.values).sum()), "n": len(q), "share": po,
                      "kappa": k, "ci_low": lo, "ci_high": hi})
agreement = pd.DataFrame(agreement)

# ---------- the author's decisions on the same 50 articles ----------
pass2 = a50[a50["author_pass2_eligible"].notna()].copy()          # both models gave these 30 articles the same codes
rest = a50[a50["author_first_decision"].notna()].copy()           # 20 articles on which the models disagreed
own = pass2["author_pass2_eligible"].astype(int)
two = pass2[(own == 1) & (pass2["eligible_claude"] == 1)]
human = []
for label, x, y in (("first pass, eligibility", pass2["author_pass1_eligible"].astype(int), pass2["eligible_claude"]),
                    ("second pass, eligibility", own, pass2["eligible_claude"]),
                    ("second pass, version (eligible in both)", two["author_pass2_version"], two["version_claude"])):
    po, k = kappa(x, y)
    lo, hi = kappa_ci(x, y)
    human.append({"comparison": label, "matched": int((x.values == y.values).sum()), "n": len(x), "share": po,
                  "kappa": k, "ci_low": lo, "ci_high": hi})
q = pass2[pass2["author_pass1_after_question"].notna()]
human.append({"comparison": "first pass, answers after a clarifying question",
              "matched": int((q["author_pass1_after_question"] == q["eligible_claude"]).sum()), "n": len(q)})
same30 = (own == pass2["eligible_claude"]) & ((own == 0) | (pass2["author_pass2_version"] == pass2["version_claude"]))
by_version = rest["author_first_decision"].isin(list("CSROU"))
same20 = np.where(by_version, rest["author_first_decision"] == rest["version_claude"],
                  rest["author_first_decision"] == rest["eligible_claude"].astype(str))
lo, hi = wilson(int(same30.sum() + same20.sum()), len(a50))
human.append({"comparison": "all decisions the same, 30 articles", "matched": int(same30.sum()), "n": len(pass2)})
human.append({"comparison": "first decision on disputed articles", "matched": int(same20.sum()), "n": len(rest)})
human.append({"comparison": "all 50 articles (interval of the share)", "matched": int(same30.sum() + same20.sum()),
              "n": len(a50), "share": (same30.sum() + same20.sum()) / len(a50), "ci_low": lo, "ci_high": hi})
human = pd.DataFrame(human)
human["share"] = human["matched"] / human["n"]

# If the author's second pass were right, only this part of the eligible articles would remain
kept = own[pass2["eligible_claude"] == 1].mean()
n_c = int(elig["corrected"].sum())
sensitivity = pd.concat([sensitivity, pd.DataFrame([share(n_c, n_c + int((N - n_c) * kept),
                         f"eligible articles reduced as in the author's second pass (x {kept:.2f})")])], ignore_index=True)

# ---------- power with the actual number of articles per year ----------
sizes = np.array([int((elig["year"] == y).sum()) for y in YEARS])
rng, power, s = np.random.default_rng(SEED), [], np.arange(4)
for first, last in ((.05, .10), (.05, .15), (.05, .20), (.05, .30)):
    k = rng.binomial(sizes, np.linspace(first, last, 4), (20000, 4))
    p, m = k.sum(1) / sizes.sum(), (sizes * s).sum() / sizes.sum()
    var = p * (1 - p) * ((sizes * s ** 2).sum() - sizes.sum() * m ** 2)
    with np.errstate(all="ignore"):
        z = np.where(var > 0, ((k * s).sum(1) - k.sum(1) * m) / np.sqrt(var), 0)
    power.append({"share_2023": first, "share_2026": last, "power": (np.abs(z) > norm.ppf(.975)).mean()})
power = pd.DataFrame(power)

for name, t in (("shares", shares), ("sensitivity_H1", sensitivity), ("shares_by_year", years), ("trends", trends),
                ("other_checks", other), ("model_agreement", agreement), ("human_agreement", human), ("power_actual_sample", power)):
    t.to_csv(OUT / f"{name}.csv", index=False)
    print(f"\n{name}\n{t.round(4).to_string(index=False)}")
print(f"\nOpenAlex and full text agree on citations in {matched} of {len(chk)} articles")

# ---------- figures ----------
plt.rcParams.update({"font.size": 8, "axes.spines.top": False, "axes.spines.right": False, "legend.frameon": False})
fig, ax = plt.subplots(figsize=(6.2, 2.5), layout="constrained")
names = {"U": "Cannot be determined (U)", "O": "Original (O)", "R": "Re-extracted (R)", "S": "Own correction (S)", "C": "Corrected (C)"}
for i, v in enumerate(names):
    r = shares.set_index("indicator").loc[f"version {v}"]
    ax.barh(i, 100 * r["share"], height=.6, color="#0072B2" if v == "C" else "#A6A6A6")
    ax.errorbar(100 * r["share"], i, xerr=[[100 * (r["share"] - r["ci_low"])], [100 * (r["ci_high"] - r["share"])]], color="#222222", capsize=3, lw=1.1)
    ax.text(100 * r["ci_high"] + 1.4, i, f"{int(r['k'])} of {int(r['n'])}", va="center")
ax.set_yticks(range(5), names.values()); ax.set_xlim(0, 72); ax.set_xlabel("Share of articles, %")
fig.savefig(OUT / "fig1_versions.png", dpi=400); plt.close(fig)

fig, axes = plt.subplots(1, 2, figsize=(6.6, 2.9), layout="constrained")
spec = [(axes[0], "corrected version, sample", "#0072B2", "o", "-", -.07, "Corrected version"),
        (axes[0], "cites an error report, sample", "#B34700", "s", "--", .07, "Cites error reports"),
        (axes[1], "cites an error report, all retrieved", "#B34700", "s", "--", 0, None)]
for ax, name, col, mk, ls, dx, lab in spec:
    d = years[years["series"] == name]
    ax.errorbar(d["year"] + dx, 100 * d["share"], yerr=[(100 * (d["share"] - d["ci_low"])).clip(0), (100 * (d["ci_high"] - d["share"])).clip(0)],
                color=col, marker=mk, ls=ls, ms=5, capsize=2.5, label=lab, clip_on=False)
for ax, title, top in ((axes[0], f"a  Coded sample (n = {N})", 32), (axes[1], f"b  All retrieved articles (n = {len(refs):,})", 10)):
    ax.set_title(title, loc="left"); ax.set_ylim(0, top); ax.set_xticks(YEARS); ax.set_xlabel("Publication year"); ax.grid(axis="y", color="#E6E6E6")
axes[0].set_ylabel("Share of articles, %"); fig.legend(loc="outside lower center", ncols=2)
fig.savefig(OUT / "fig2_years.png", dpi=400); plt.close(fig)
