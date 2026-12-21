"""One-off: find the SIAT dataset with monthly services EXPORTS by type (travel row)."""
from pathlib import Path
from .util import http_get
out = Path("reports/siat_probe"); out.mkdir(parents=True, exist_ok=True)
for i in list(range(1490, 1503)):
    t = http_get(f"https://api.siat.stat.uz/sdmx/{i}/table/download/?download_format=csv", timeout=60, retries=2) or ""
    (out / f"{i}.csv").write_text(t, encoding="utf-8")
    first = t.splitlines()[:3]
    print(i, len(t), " | ".join(first)[:300])
