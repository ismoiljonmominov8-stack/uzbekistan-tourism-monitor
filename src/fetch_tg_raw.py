"""One-off: save the public web preview of the statistics committee's Telegram channels (to build a parser)."""
from pathlib import Path
from .util import http_get

out = Path("reports/tg_raw"); out.mkdir(parents=True, exist_ok=True)
for name, url in [("ru_1667", "https://t.me/s/statistika_ru/1667"), ("ru_list", "https://t.me/s/statistika_ru"),
                  ("uz_list", "https://t.me/s/statistika_rasmiy"), ("uz2_list", "https://t.me/s/statistikauz")]:
    html = http_get(url, retries=2, timeout=40) or ""
    (out / f"{name}.html").write_text(html, encoding="utf-8")
    print(name, len(html))
