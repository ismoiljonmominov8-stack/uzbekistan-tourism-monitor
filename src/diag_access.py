"""One-off: split Uzbekistan-page views by device (desktop / mobile web / app) and agent, to spot automated traffic."""
from .util import http_get
import json

LANGS = {"en": "Uzbekistan", "ru": "Узбекистан", "de": "Usbekistan", "fr": "Ouzbékistan", "tr": "Özbekistan"}
out = []
for lang, art in LANGS.items():
    for access, agent in (("desktop", "user"), ("mobile-web", "user"), ("mobile-app", "user"), ("all-access", "automated")):
        url = (f"https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/{lang}.wikipedia/{access}/{agent}/"
               f"{art}/daily/20261118/20261206")
        raw = http_get(url, retries=3, timeout=40) or "{}"
        items = json.loads(raw).get("items", [])
        out.append(f"{lang} {access:10s} {agent:9s} " + " ".join(str(i['views']) for i in items))
open("reports/diag_access.txt", "w").write("dates 2026-11-18 .. 2026-12-06\n" + "\n".join(out) + "\n")
print("\n".join(out))
