"""One-off: save stat.uz services-export press releases (PDF) and their text, to build a parser."""
from pathlib import Path
import io, re
import requests
from pypdf import PdfReader

out = Path("reports/services_raw"); out.mkdir(parents=True, exist_ok=True)
urls = ["https://stat.uz/img/news/press_release_uzb_p97196.pdf",
        "https://yep.uz/wp-content/uploads/2026/08/savdo-statistikasi-2026-1-6.pdf"]
# also look for the latest services-export news pages on stat.uz (uz list)
for u in urls:
    try:
        r = requests.get(u, timeout=60, headers={"User-Agent": "Mozilla/5.0"})
        name = re.sub(r"[^a-z0-9]+", "_", u.split("/")[-1].lower())
        (out / name).write_bytes(r.content)
        text = "\n".join((p.extract_text() or "") for p in PdfReader(io.BytesIO(r.content)).pages)
        (out / (name + ".txt")).write_text(text, encoding="utf-8")
        print(u, r.status_code, len(r.content), len(text))
    except Exception as e:
        print(u, "failed", e)
