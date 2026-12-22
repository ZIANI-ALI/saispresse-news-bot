"""Nchr mra we7da l maqal DGSN 2026 f saispress.com (/api/bot/publish)."""
import os
import sys
import time
from pathlib import Path

import requests

D = Path(__file__).resolve().parent
head, body = (D / "article-site.txt").read_text(encoding="utf-8").strip().split("\n\n", 1)
meta = dict(line.split(": ", 1) for line in head.splitlines())
data = {"title": meta["العنوان"], "body": body, "category": meta["الركن"], "excerpt": "", "sources": "[]"}
image = (D / meta["الصورة"]).read_bytes()

for pause in (0, 5, 15, 30):  # retry safe: site kayrja3 nefs l article ila nefs l 3onwan f 15 d9i9a
    time.sleep(pause)
    try:
        r = requests.post(os.environ["SITE_PUBLISH_URL"], data=data, timeout=(10, 60),
                          files={"image": ("saispress-site.jpg", image, "image/jpeg")},
                          headers={"Authorization": f"Bearer {os.environ['BOT_PUBLISH_SECRET']}",
                                   "User-Agent": "Mozilla/5.0 (compatible; SaispressBot/1.0)"})
    except requests.RequestException as ex:
        print("ghalat:", ex.__class__.__name__)
        continue
    print("HTTP", r.status_code, r.text[:600])
    if r.ok and r.json().get("url"):
        sys.exit(0)
    if r.status_code < 500:
        break
sys.exit(1)
