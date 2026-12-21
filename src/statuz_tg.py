"""Second source for official arrival figures: the statistics committee's Telegram channel (@statistika_ru).
In December 2026 the January-November figures were announced only there — the stat.uz website had no news page,
so the website scanner never saw them. Posts are read from the public web preview (t.me/s/...)."""
from __future__ import annotations

import re

from bs4 import BeautifulSoup

from .util import http_get, log

CHANNEL = "https://t.me/s/statistika_ru"
MONTH_STEMS = ["янв", "фев", "мар", "апр", "ма", "июн", "июл", "авг", "сен", "окт", "ноя", "дек"]
COUNTRIES_RU = {
    "кыргызская республика": "Kyrgyzstan", "кыргызстан": "Kyrgyzstan", "киргизия": "Kyrgyzstan",
    "казахстан": "Kazakhstan", "таджикистан": "Tajikistan", "россия": "Russia", "российская федерация": "Russia",
    "афганистан": "Afghanistan", "китай": "China", "туркменистан": "Turkmenistan", "турция": "Türkiye",
    "индия": "India", "германия": "Germany", "республика корея": "Republic of Korea", "южная корея": "Republic of Korea",
    "корея": "Republic of Korea", "сша": "United States", "соединенные штаты": "United States", "япония": "Japan",
    "италия": "Italy", "франция": "France", "великобритания": "United Kingdom", "испания": "Spain",
    "беларусь": "Belarus", "азербайджан": "Azerbaijan", "пакистан": "Pakistan", "иран": "Iran", "израиль": "Israel",
    "малайзия": "Malaysia", "индонезия": "Indonesia", "украина": "Ukraine", "армения": "Armenia", "грузия": "Georgia",
}
NUM = r"(\d{1,3}(?:[\s\u00a0\u202f]\d{3})+|\d+(?:[.,]\d+)?)\s*(млн|тыс\.?)?"


def _month(word: str) -> int | None:
    w = word.lower()
    if w.startswith("май") or w.startswith("мае"):
        return 5
    for i, stem in enumerate(MONTH_STEMS):
        if stem != "ма" and w.startswith(stem):
            return i + 1
    return None


def _amount(num: str, unit: str | None) -> tuple[int, bool]:
    num = re.sub(r"[\s\u00a0\u202f]", "", num)
    if unit and unit.startswith("млн"):
        return round(float(num.replace(",", ".")) * 1_000_000), False
    if unit and unit.startswith("тыс"):
        return round(float(num.replace(",", ".")) * 1_000), False
    return int(num.replace(",", "").replace(".", "")), True


def parse_post(text: str) -> dict | None:
    """National inbound-tourism post -> rel dict in the same shape as statuz.parse_release()."""
    flat = re.sub(r"\s+", " ", text.replace("—", "-").replace("–", "-"))
    if "посетили узбекистан в туристических целях" not in flat.lower() and "прибыло в узбекистан" not in flat.lower():
        return None
    p = re.search(r"в\s+январе(?:\s*-\s*([а-яё]+))?\s+(20\d\d)\s+года", flat, re.I)
    if p:
        year, month = int(p.group(2)), (_month(p.group(1)) if p.group(1) else 1)
    else:
        p = re.search(r"в\s+(20\d\d)\s+году", flat, re.I)
        if not p:
            return None
        year, month = int(p.group(1)), 12
    if not month:
        return None
    t = re.search(rf"{NUM}\s+иностранных граждан посетили узбекистан", flat, re.I)
    if not t:
        return None
    total, total_exact = _amount(t.group(1), t.group(2))
    countries = {}
    for line in text.splitlines():
        m = re.match(rf"\s*([А-ЯЁа-яё .()-]+?)\s*[-–—]\s*{NUM}\s*(?:человек|чел)", line.replace("—", "-").replace("–", "-"))
        if not m:
            continue
        name = COUNTRIES_RU.get(m.group(1).strip().lower())
        if not name:
            log.warning("telegram: unknown country %r", m.group(1))
            continue
        countries[name] = _amount(m.group(2), m.group(3))
    if len(countries) < 5:
        return None
    return {"year": year, "month": month, "total": total, "total_exact": total_exact, "countries": countries,
            "notes": ["Statistika qo'mitasi Telegram kanali"]}


def releases(seen: set[str]) -> list[tuple[str, dict]]:
    """[(post url, rel)] for national inbound posts not seen before. Marks every inspected post as seen."""
    html = http_get(CHANNEL, retries=2, timeout=40)
    if not html:
        log.warning("telegram: channel preview not reachable")
        return []
    out = []
    for msg in BeautifulSoup(html, "html.parser").select(".tgme_widget_message"):
        post = msg.get("data-post")
        body = msg.select_one(".tgme_widget_message_text")
        if not post or not body:
            continue
        url = f"https://t.me/{post}"
        if url in seen:
            continue
        seen.add(url)
        rel = parse_post(body.get_text("\n"))
        if rel:
            out.append((url, rel))
    return out
