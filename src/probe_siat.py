"""One-off: download SIAT 1496 (services exports by type, monthly) and 1501 for format."""
import json
from pathlib import Path
from .util import http_get
out = Path("reports/siat_probe"); out.mkdir(parents=True, exist_ok=True)
for i in (1496, 1501):
    meta = json.loads(http_get(f"https://api.siat.stat.uz/sdmx/{i}/table/download/?download_format=csv", timeout=60) or "{}")
    t = http_get(meta["file"], timeout=90) or ""
    (out / f"{i}_data.csv").write_text(t, encoding="utf-8")
    print(i, len(t)); print("\n".join(t.splitlines()[:6])[:1500])
