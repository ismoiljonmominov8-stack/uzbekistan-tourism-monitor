"""Tourism income: money foreign visitors spend in Uzbekistan ("Safarlar (turizm)" services exports).

Official sources
  * SIAT dataset 1496 "Xizmatlar eksporti (xizmatlar turi bo'yicha, oylik)", row 9904 "Safarlar (turizm)":
    year-to-date, million US$, monthly since 2021 (open data, statistics committee).
  * Tourism Committee: split of the same income into Central Asian countries vs all other countries
    (data/income_groups.csv, entered by hand when published).
Derived (our calculation, stated as such)
  * monthly income = difference of year-to-date values
  * US$ per visitor = monthly income / monthly arrivals (stat.uz)
  * per-group US$ per visitor = group income / group arrivals
  * forecast: forecast arrivals x US$ per visitor (same month last year x this year's change in spend per visitor)
"""
from __future__ import annotations

import csv
import io
import json

import pandas as pd

from . import config, statuz
from .util import http_get, log, read_json, write_json

SIAT_TRAVEL = 1496
TRAVEL_CODE = "9904"
CSV = config.DATA / "tourism_income.csv"            # year, month, ytd (million US$)
GROUPS = config.DATA / "income_groups.csv"          # official Central Asia vs others splits
STATE = config.DATA / "income_state.json"
CENTRAL_ASIA = ("Kazakhstan", "Kyrgyzstan", "Tajikistan", "Turkmenistan")


def parse_siat(text: str) -> pd.DataFrame:
    rows = list(csv.reader(io.StringIO(text)))
    hdr = rows[0]
    row = next(r for r in rows if r and r[0] == TRAVEL_CODE)
    out = []
    for h, v in zip(hdr[5:], row[5:]):
        if v.strip() and "-M" in h:
            out.append((int(h[:4]), int(h[-2:]), float(v.replace(",", "."))))
    return pd.DataFrame(out, columns=["year", "month", "ytd"])


def load() -> pd.DataFrame:
    return pd.read_csv(CSV) if CSV.exists() else pd.DataFrame(columns=["year", "month", "ytd"])


def collect(max_age_days: int = 3) -> list[tuple[int, int]]:
    """Refresh from SIAT every few days. Returns the (year, month) periods that are new."""
    state = read_json(STATE, {})
    today = pd.Timestamp.today().normalize()
    if state.get("checked") and (today - pd.Timestamp(state["checked"])).days < max_age_days:
        return []
    meta = http_get(f"https://api.siat.stat.uz/sdmx/{SIAT_TRAVEL}/table/download/?download_format=csv", timeout=60)
    try:
        url = json.loads(meta or "{}")["file"]
        df = parse_siat(http_get(url, timeout=90) or "")
    except Exception as e:  # noqa: BLE001
        log.warning("income: SIAT %s not readable: %s", SIAT_TRAVEL, e)
        return []
    old = load()
    have = {(int(r.year), int(r.month)) for r in old.itertuples()}
    new = [(int(r.year), int(r.month)) for r in df.itertuples() if (int(r.year), int(r.month)) not in have]
    df.to_csv(CSV, index=False)
    write_json(STATE, {"checked": today.date().isoformat(), "latest": f"{df.year.max()}-{df[df.year == df.year.max()].month.max():02d}"})
    if new:
        log.info("income: %d new month(s), latest %s", len(new), new[-1])
    return new


def arrivals_total() -> pd.DataFrame:
    """Monthly arrivals (all foreign visitors); December = official yearly total minus January-November."""
    mon = statuz.monthly()
    tot = mon[mon["country"] == "TOTAL"][["year", "month", "arrivals"]].copy()
    ytd = statuz.load()
    yearly = statuz.load_yearly()
    yearly = yearly[yearly["country"] != "TOTAL"].groupby("year")["arrivals"].sum()
    for y, total in yearly.items():
        nov = ytd[(ytd["year"] == y) & (ytd["month"] == 11) & (ytd["country"] == "TOTAL")]
        if len(nov) and not ((tot["year"] == y) & (tot["month"] == 12)).any():
            tot = pd.concat([tot, pd.DataFrame([{"year": y, "month": 12, "arrivals": total - int(nov["ytd"].iloc[0])}])])
    return tot


def monthly() -> pd.DataFrame:
    """year, month, income (million US$), arrivals, usd_per_visitor, yoy (income vs same month last year)."""
    d = load().sort_values(["year", "month"]).copy()
    if d.empty:
        return d
    d["income"] = d.groupby("year")["ytd"].diff().fillna(d["ytd"])
    tot = arrivals_total()
    d = d.merge(tot, on=["year", "month"], how="outer").sort_values(["year", "month"]).reset_index(drop=True)
    d["usd_per_visitor"] = d["income"] * 1e6 / d["arrivals"]
    prev = d.set_index(["year", "month"])["income"]
    d["yoy"] = [r.income / prev.get((r.year - 1, r.month)) - 1 if (r.year - 1, r.month) in prev.index else None
                for r in d.itertuples()]
    # a month far above its neighbours is shown but flagged (June 2026: ~2x neighbouring months)
    roll = d["income"].rolling(3, center=True, min_periods=2).median()
    d["flag"] = d["income"] > 1.4 * roll
    return d


def groups() -> pd.DataFrame:
    """Official Central Asia vs other split with US$ per visitor for each group (our calculation)."""
    if not GROUPS.exists():
        return pd.DataFrame()
    g = pd.read_csv(GROUPS)
    ytd = statuz.load()
    out = []
    for r in g.itertuples():
        a = ytd[(ytd["year"] == r.year) & (ytd["month"] == r.month)]
        total_arr = a.loc[a["country"] == "TOTAL", "ytd"].sum()
        ca_arr = a.loc[a["country"].isin(CENTRAL_ASIA), "ytd"].sum()
        inc = r.income_musd
        out.append({"year": r.year, "month": r.month, "income_musd": inc, "ca_share": r.ca_share,
                    "ca_income": inc * r.ca_share, "other_income": inc * (1 - r.ca_share),
                    "ca_arrivals": ca_arr, "other_arrivals": total_arr - ca_arr,
                    "ca_usd_per_visitor": inc * r.ca_share * 1e6 / ca_arr if ca_arr else None,
                    "other_usd_per_visitor": inc * (1 - r.ca_share) * 1e6 / (total_arr - ca_arr) if total_arr > ca_arr else None,
                    "source": r.source})
    return pd.DataFrame(out)


def forecast() -> list[dict]:
    """Income for the forecast months: forecast arrivals x expected US$ per visitor."""
    from . import scorecard
    d = monthly()
    if d.empty:
        return []
    cur = scorecard.current().get("TOTAL", {}).get("rows", [])
    ok = d[d["usd_per_visitor"].notna() & ~d["flag"].fillna(False).astype(bool)]
    upv = ok.set_index(["year", "month"])["usd_per_visitor"]
    # this year's change in spend per visitor: last 3 comparable months
    chg = [upv[(y, m)] / upv[(y - 1, m)] for (y, m) in list(upv.index)[-3:] if (y - 1, m) in upv.index]
    g = float(pd.Series(chg).median()) if chg else 1.0
    out = []
    # nowcast: months whose arrivals are official but whose income is not published yet
    for r in d[d["income"].isna() & d["arrivals"].notna()].itertuples():
        base = upv.get((r.year - 1, r.month))
        if base is None:
            continue
        per = base * g
        out.append({"target": f"{r.year}-{r.month:02d}", "usd_per_visitor": per, "income": r.arrivals * per / 1e6,
                    "lo": r.arrivals * per * 0.85 / 1e6, "hi": r.arrivals * per * 1.15 / 1e6, "kind": "nowcast"})
    for r in cur:
        y, m = map(int, r["target"].split("-"))
        base = upv.get((y - 1, m))
        if base is None:                         # no same month last year: last 3 months' average
            base, gg = float(ok["usd_per_visitor"].tail(3).mean()), 1.0
        else:
            gg = g
        per = base * gg
        out.append({"target": r["target"], "usd_per_visitor": per, "income": r["forecast"] * per / 1e6,
                    "lo": r["lo"] * per * 0.85 / 1e6, "hi": r["hi"] * per * 1.15 / 1e6, "kind": "forecast"})
    return out


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "seed":
        df = parse_siat(open(sys.argv[2], encoding="utf-8").read())
        df.to_csv(CSV, index=False)
        print(len(df), "rows")
    d = monthly()
    print(d.tail(14).round(1).to_string(index=False))
    print(groups().round(1).to_string(index=False))
    print(pd.DataFrame(forecast()).round(1).to_string(index=False))
