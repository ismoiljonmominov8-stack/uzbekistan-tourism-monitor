"""Analyst agent: turns the collected data into daily, weekly and monthly Telegram posts."""
from datetime import date, timedelta

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

from . import causes, config, events, pageviews, statuz  # noqa: E402
from .texts import market_name, month_name, t  # noqa: E402
from .util import admin_id, channel_id, esc, log, read_json, send_message, send_photo, write_json  # noqa: E402

STATE = config.DATA / "post_state.json"


def _fmt_change(c: float) -> str:
    arrow = "▲" if c >= 0.05 else "▼" if c <= -0.05 else "•"
    return f"{c:+.0%} {arrow}"


def single_article_spike(df: pd.DataFrame, lang: str, day) -> str | None:
    """If one article explains >80 % of a market's jump, the spike may be automated traffic
    or a single viral link rather than real travel interest. Returns that article or None."""
    d = df[df["lang"] == lang].copy()
    d["date"] = pd.to_datetime(d["date"])
    today = d[d["date"] == day].set_index("article")["views"]
    base = d[(d["date"] < day) & (d["date"] >= day - pd.Timedelta(days=config.BASELINE_DAYS))]
    avg = base.groupby("article")["views"].mean()
    diff = (today - avg).dropna()
    total = diff.sum()
    if total <= 0 or diff.empty:
        return None
    top = diff.idxmax()
    return top if diff[top] / total > 0.8 else None


def daily_text(df: pd.DataFrame, wide: pd.DataFrame, day) -> str | None:
    """The daily index message for `day` (None if there is not enough history)."""
    ds = day.strftime("%d.%m.%Y")
    mv = pageviews.movers(wide, day)
    if not mv:
        return None
    if max(abs(m["change"]) for m in mv) < 0.10:
        return t("quiet").format(date=ds)
    lines = [f"<b>{t('daily_title').format(date=ds)}</b>", "", t("movers")]
    for m in mv[: config.TOP_MOVERS]:
        flag = config.MARKETS[m["lang"]]["flag"]
        tag = ""
        if m["unusual"]:
            tag = t("tag_unusual")
        elif abs(m["change"]) >= 0.10:
            tag = t("tag_small").format(n=int(round(m["avg"]))) if m["avg"] < config.SMALL_MARKET else t("tag_normal")
        lines.append(f"{flag} {esc(market_name(m['lang']))}  <b>{_fmt_change(m['change'])}</b>  "
                     f"({t('views_n').format(n=m['views'])}){tag}")
        if not m["unusual"]:   # unusual markets get the full cause list further down
            try:
                for x in [x for x in causes.topics(m["lang"], day) if not x["general"]]:
                    lines.append("    " + t("topic_line").format(title=esc(x["title"]),
                                                                 when=f" ({x['when']})" if x.get("when") else ""))
            except Exception as e:  # noqa: BLE001
                log.warning("topics for %s failed: %s", m["lang"], e)
    try:
        for x in causes.topics(None, day, general=True):
            lines.append(t("topic_general").format(title=esc(x["title"]), when=x["when"]))
    except Exception as e:  # noqa: BLE001
        log.warning("general topics failed: %s", e)
    top = pageviews.most_viewed_article(df, day)
    if top:
        lines += ["", t("most_viewed").format(article=top)]
    up, n = pageviews.trend_7d(wide)
    if n:
        lines.append(t("trend").format(up=up, n=n))
    spikes = [m for m in mv if m["unusual"]]
    if spikes:
        names = ", ".join(f"{market_name(m['lang'])} {m['change']:+.0%}" for m in spikes)
        lines += ["", t("spike").format(markets=esc(names))]
        for m in spikes:
            art = single_article_spike(df, m["lang"], day)
            if art:
                lines.append(t("bot_warning").format(market=esc(market_name(m["lang"])), article=esc(art)))
        icon = {"strong": "●", "possible": "◐", "weak": "○", "info": "·"}
        for m in spikes[: config.CAUSE_MARKETS]:
            try:
                found = causes.data_causes(df, wide, day, m, mv)
                web = causes.search_causes(m, day, causes.pages_text(df, m["lang"], day))
            except Exception as e:  # noqa: BLE001 — the post must go out even if this part fails
                log.warning("causes for %s failed: %s", m["lang"], e)
                continue
            lines += ["", t("causes_title").format(market=esc(market_name(m["lang"])), change=f"{m['change']:+.0%}")]
            lines += [f"{icon[c['strength']]} {esc(c['text'])}" for c in found]
            if web:
                lines.append(t("web_title"))
                lines += [f"• {esc(w['headline'])} — {esc(w['why'])} <a href=\"{w['url']}\">{'manba' if config.POST_LANG == 'uz' else 'source'}</a>" for w in web]
    why = pageviews.explain(wide, day, mv[: config.TOP_MOVERS])
    reasons = [t("why_weekday").format(market=esc(market_name(w["lang"])), weekday=t("weekdays")[day.dayofweek],
                                       pct=w["pct"], dir=t("dir_up") if w["up"] else t("dir_down"))
               for w in why["weekday"]]
    # small markets are now marked on their own line (tag_small)
    if why.get("yoy") is not None:
        reasons.append(t("why_yoy").format(raw=why["yoy_raw"], wiki=why["wiki_trend"], pct=why["yoy"]))
    y = why.get("yoy")
    yoy_text = "" if y is None else t("yoy_up") if y >= 0.10 else t("yoy_down") if y <= -0.10 else t("yoy_flat")
    if reasons:
        lines += ["", t("why_title")] + reasons
    if spikes:
        lines += ["", "<b>" + t("concl_unusual").format(
            markets=esc(", ".join(market_name(m["lang"]) for m in spikes))) + "</b>"]
    else:
        lines += ["", "<b>" + t("concl_normal").format(yoy_text=yoy_text).strip() + "</b>"]
    if config.CHART_URL:
        lines.append(t("chart_link").format(url=config.CHART_URL))
    lines += ["", f"<i>{t('footnote')}</i>", f"<i>{t('us_note')}</i>"]
    return "\n".join(lines)


STALE_DAYS = 5


def daily(force=False):
    state = read_json(STATE, {})
    df = pageviews.load()
    wide = pageviews.market_daily(df)
    if wide.empty:
        log.info("daily: no data yet")
        return
    day = wide.index.max()
    # Wikimedia sometimes publishes 2-4 days late (Oct-Nov 2026); a 4-day-old index is still news, older is not
    if day.date() < date.today() - timedelta(days=STALE_DAYS):
        log.info("daily: newest data is %s, not posting stale numbers", day.date())
        return
    if state.get("daily") == str(day.date()) and not force:
        log.info("daily: already posted for %s", day.date())
        return
    text = daily_text(df, wide, day)
    if text is None:
        log.info("daily: not enough history for a baseline yet")
        return
    send_message(channel_id(), text)
    state["daily"] = str(day.date())
    write_json(STATE, state)
    log.info("daily: index for %s posted", day.date())


def _trends_lines() -> list[str]:
    """Google Trends block for the weekly post: Uzbekistan's share among 5 similar destinations, by country
    (the only per-country source — Wikipedia languages cannot separate e.g. the USA from other English readers)."""
    try:
        from . import trends
        from .history import TRENDS_GEO
        df = trends.load()
        df = df[df["geo"].isin(TRENDS_GEO) & (df["destination"] == "Uzbekistan")].copy()
        df["period"] = df["period"].astype(str)
        snaps = sorted(p for p in df["period"].unique() if p.startswith("90d-"))
        if not snaps:
            return []
        cur = df[df["period"] == snaps[-1]].set_index("geo")["share"]
        prev = df[df["period"] == snaps[-2]].set_index("geo")["share"] if len(snaps) > 1 else pd.Series(dtype=float)
        out = ["", t("trends_title")]
        for geo in cur.sort_values(ascending=False).index:
            was = f" ({t('trends_prev')} {int(prev[geo])}%)" if geo in prev.index else ""
            out.append(f"{TRENDS_GEO[geo]}: {int(cur[geo])}%{was}")
        return out + [f"<i>{t('trends_note')}</i>"]
    except Exception as e:  # noqa: BLE001 — the weekly post must go out anyway
        log.warning("trends block failed: %s", e)
        return []



def weekly_chart(weeks, path):
    """Small multiples: one panel per market with its own scale (a shared index made the 10 lines pile up in one
    band and look alike). Bars = weekly views; last week coloured green/red with its change vs the week before."""
    from matplotlib.ticker import FuncFormatter
    cols = sorted(weeks.columns, key=lambda c: -weeks[c].iloc[-4:].sum())   # biggest markets first
    n, ncol = len(cols), 5
    nrow = -(-n // ncol)
    fig, axes = plt.subplots(nrow, ncol, figsize=(12, 2.5 * nrow + 0.6), dpi=150)
    axes = list(axes.flatten()) if hasattr(axes, "flatten") else [axes]
    x = range(len(weeks))
    for ax, lang in zip(axes, cols):
        v = weeks[lang].values
        chg = v[-1] / v[-2] - 1 if v[-2] else 0
        last = "#3E6B4F" if chg >= 0.05 else "#9B3B32" if chg <= -0.05 else "#C9A04A"
        ax.bar(x, v, color=["#B9C2D0"] * (len(v) - 1) + [last], width=0.75)
        ax.set_title(f"{market_name(lang)}  {chg:+.0%}", fontsize=10.5, loc="left",
                     color=last if abs(chg) >= 0.05 else "#14213D", fontweight="bold")
        ax.yaxis.set_major_formatter(FuncFormatter(lambda y, _: (f"{y/1000:.0f}k" if y >= 10000 else f"{y/1000:.1f}".rstrip("0").rstrip(".") + "k")
                                                     if y >= 1000 else f"{y:.0f}"))
        ax.set_xticks([0, len(v) - 1])
        ax.set_xticklabels([weeks.index[0].strftime("%d.%m"), weeks.index[-1].strftime("%d.%m")], fontsize=8)
        ax.tick_params(axis="y", labelsize=8)
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(axis="y", alpha=0.25)
        ax.set_ylim(0, max(v) * 1.15)
    for ax in axes[n:]:
        ax.axis("off")
    fig.suptitle(t("weekly_caption"), fontsize=12, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    fig.savefig(path)
    plt.close(fig)

def weekly():
    wide = pageviews.market_daily(pageviews.load())
    if len(wide) < 7 * 13:
        log.info("weekly: not enough data")
        return
    # complete weeks only (Mon-Sun)
    weeks = wide.resample("W-SUN").sum()
    last_full = weeks.index[-1] if wide.index.max().weekday() == 6 else weeks.index[-2]
    state = read_json(STATE, {})
    if state.get("weekly") == str(last_full.date()):
        log.info("weekly: already posted for the week ending %s", last_full.date())
        return
    weeks = weeks.loc[:last_full].iloc[-12:]
    weeks = weeks[[c for c in weeks.columns if config.MARKETS.get(c, {}).get("group") != "neighbour"]]
    index = weeks / weeks.iloc[0] * 100

    config.CHARTS.mkdir(exist_ok=True)
    path = config.CHARTS / "weekly.png"
    weekly_chart(weeks, path)

    change = weeks.iloc[-1] / weeks.iloc[-2] - 1
    start = (last_full - pd.Timedelta(days=6)).strftime("%d.%m")
    lines = [f"<b>{t('weekly_title').format(start=start, end=last_full.strftime('%d.%m.%Y'))}</b>", ""]
    for lang in change.sort_values(ascending=False).index:
        lines.append(t("weekly_line").format(flag=config.MARKETS[lang]["flag"], name=esc(market_name(lang)),
                                             change=change[lang]))
    send_photo(channel_id(), path, "\n".join(lines))
    tr = _trends_lines()
    if tr:   # separate message: photo captions are limited to 1,024 characters
        send_message(channel_id(), "\n".join(tr).strip())
    state["weekly"] = str(last_full.date())
    write_json(STATE, state)



def _forecast_check(rel: dict) -> list[str]:
    """How the live forecasts for this month did (latest set made before the release)."""
    try:
        from .scorecard import NAME_UZ
        sc = pd.read_csv(config.DATA / "forecast_scores.csv")
        ym = f"{rel['year']}-{rel['month']:02d}"
        live = sc[(sc["kind"] == "live") & (sc["target"] == ym) & sc["actual"].notna()]
        if live.empty:
            return []
        live = live[live["made_on"] == live["made_on"].max()]
        out = ["", t("fc_check_title").format(made=live["made_on"].iloc[0])]
        tot = live[live["level"] == "TOTAL"]
        if len(tot):
            r = tot.iloc[0]
            out.append(t("fc_check_total").format(f=int(r.forecast), a=int(r.actual), e=r.error,
                                                  ok="✅" if r.inside else "❌"))
        c = live[live["level"] != "TOTAL"]
        if len(c):
            worst = c.loc[c["error"].abs().idxmax()]
            out.append(t("fc_check_countries").format(n=int(c["inside"].sum()), k=len(c), mae=c["error"].abs().mean(),
                                                      worst=NAME_UZ.get(worst.level, worst.level), we=worst.error))
        return out
    except Exception as e:  # noqa: BLE001 — the release post must go out anyway
        log.warning("forecast check line failed: %s", e)
        return []


def income_post(new_periods=None):
    """Monthly tourism income post (official SIAT data + our per-visitor calculation + forecast)."""
    text = income_text()
    if text:
        send_message(channel_id(), text)


def income_text() -> str:
    """Text of the tourism income report (channel post and the bot's 💰 button)."""
    from . import income
    d = income.monthly()
    d = d[d["income"].notna()]
    if d.empty:
        return ""
    r = d.iloc[-1]
    y, mth = int(r.year), int(r.month)
    lines = [f"<b>{t('inc_title').format(month=month_name(mth), year=y)}</b>", "",
             t("inc_month").format(v=r.income, yoy=(f" ({t('inc_yoy')} {r.yoy:+.0%})" if pd.notna(r.yoy) else "")),
             t("inc_ytd").format(v=r.ytd)]
    if pd.notna(r.usd_per_visitor):
        ly = d[(d["year"] == y - 1) & (d["month"] == mth)]
        was = f" ({t('inc_ly')} ${ly.usd_per_visitor.iloc[0]:,.0f})" if len(ly) and pd.notna(ly.usd_per_visitor.iloc[0]) else ""
        lines.append(t("inc_per").format(v=r.usd_per_visitor, was=was))
    g = income.groups()
    if len(g):
        x = g.iloc[-1]
        lines += ["", t("inc_groups").format(months=f"{month_name(1)}–{month_name(int(x.month))} {int(x.year)}"),
                  t("inc_ca").format(v=x.ca_usd_per_visitor, share=x.ca_share),
                  t("inc_other").format(v=x.other_usd_per_visitor, share=1 - x.ca_share,
                                        k=x.other_usd_per_visitor / x.ca_usd_per_visitor)]
    fc = income.forecast()
    if fc:
        lines += ["", t("inc_fc_title")]
        for f in fc[:4]:
            yy, mm = map(int, f["target"].split("-"))
            tag = t("inc_nowcast") if f.get("kind") == "nowcast" else ""
            lines.append(f"{month_name(mm)} {yy}: ~${f['income']:,.0f} mln ({f['lo']:,.0f}–{f['hi']:,.0f}){tag}")
    if d["flag"].tail(6).any():
        bad = d[d["flag"]].tail(1).iloc[0]
        lines += ["", f"<i>{t('inc_flag').format(month=month_name(int(bad.month)), year=int(bad.year), v=bad.income)}</i>"]
    lines += ["", f"<i>{t('inc_src')}</i>"]
    return "\n".join(lines)

def monthly(releases: list[dict]):
    """Post each newly published stat.uz release, compared with Wikipedia interest."""
    if not releases:
        return
    mon = statuz.monthly()
    wide = pageviews.market_daily(pageviews.load())
    for rel in releases:
        y, m = rel["year"], rel["month"]
        period = f"{month_name(1)}–{month_name(m)} {y}" if m > 1 else f"{month_name(1)} {y}"
        lines = [f"<b>{t('monthly_title').format(period=period)}</b>", "",
                 t("monthly_total").format(total=rel["total"]) + ("" if rel.get("total_exact", True) else " (≈)")]
        this = mon[(mon["year"] == y) & (mon["month"] == m)]
        tot = this[this["country"] == "TOTAL"]
        if len(tot):
            lines.append(t("monthly_month").format(n=int(tot["arrivals"].iloc[0]))
                         + ("" if bool(tot["exact"].iloc[0]) else " (≈)"))
        month_views = pd.Series(dtype=float)
        if not wide.empty:
            sel = wide[(wide.index.year == y) & (wide.index.month == m)]
            month_views = sel.sum()
        rows = []
        for lang, info in config.MARKETS.items():
            if not info["stat_names"] or lang == "ru":
                continue
            names = {statuz._norm_country(n) for n in info["stat_names"]}
            hit = this[this["country"].isin(names)]
            arrivals = (("" if bool(hit["exact"].iloc[0]) else "≈") + f"{int(hit['arrivals'].iloc[0]):,}") if len(hit) else "—"
            v = month_views.get(lang, 0)
            views = f"{int(v):,}" if v and not pd.isna(v) else "—"
            rows.append(t("monthly_row").format(flag=info["flag"], name=esc(market_name(lang)),
                                                arrivals=arrivals, views=views))
        if rows:
            lines += ["", t("monthly_markets")] + rows
        for note in rel.get("notes", []):
            if "typo" in note:
                lines.append(t("monthly_note").format(note=esc(note)))
        lines += _forecast_check(rel)
        label = "Telegram" if "t.me/" in rel["url"] else "stat.uz"
        lines += ["", f"<i>{t('monthly_src')}</i> — <a href=\"{esc(rel['url'])}\">{label}</a>"]
        if rel.get("problems"):
            # failed a sanity check: show it to the admin only, never the channel
            head = [t("check_failed")] + [f"• {esc(p)}" for p in rel["problems"]] + [""]
            send_message(admin_id() or None, "\n".join(head + lines))
        else:
            send_message(channel_id(), "\n".join(lines))


def _arr_verdict_text(v: str) -> str:
    base = v.split(" (")[0]
    out = t("arr_v").get(base, base)
    if "mixed" in v:
        out += t("arr_mixed")
    if "COVID" in v:
        out += t("arr_covid")
    if "season not controlled" in v:
        out += t("arr_season")
    return out


def event_results():
    """Post each event whose arrivals effect has just become measurable (once).
    Seeded historical events are marked as reported without posting."""
    eff = events.measure()
    new = events.new_results(eff)
    if new.empty:
        return
    origin = events.load_events().set_index("id")["origin"].to_dict()
    done = []
    for r in new.itertuples():
        done.append((r.id, r.lang))
        if origin.get(r.id) == "seed":
            continue
        lines = [f"<b>{t('ev_title').format(title=esc(r.title))}</b>",
                 t("ev_meta").format(date=r.date, type=t("types").get(r.type, r.type), market=esc(market_name(r.lang)))]
        if not pd.isna(getattr(r, "wiki_ratio", float("nan"))):
            lines.append(t("ev_wiki").format(ratio=r.wiki_ratio, peak=r.wiki_peak,
                                             verdict=("aralash" if str(getattr(r, "wiki_overlap", "") or "").strip() not in ("", "nan")
                                                      else t("wiki_v").get(r.wiki_verdict, r.wiki_verdict))))
        fmt = t("ev_arr") if r.arr_method == "monthly" else t("ev_arr_y")
        lines.append(fmt.format(window=esc(r.arr_window), before=int(r.arr_before), after=int(r.arr_after),
                                ratio=r.arr_ratio, total=r.total_ratio, excess=r.excess,
                                verdict=_arr_verdict_text(str(r.arr_verdict))))
        if not pd.isna(getattr(r, "season_year", float("nan"))):
            lines.append(t("ev_season").format(year=int(r.season_year)))
        lines += ["", f"<i>{t('ev_note')}</i>"]
        send_message(channel_id(), "\n".join(lines))
    events.mark_reported(done)
