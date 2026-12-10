"""Live collectors. Public, firm-level sources only.

- news_triggers(): Google News RSS search per account, tagged into trigger types.
- ats_ai_hiring(): counts open voice / telephony / contact-centre roles on a firm's public Greenhouse, Lever or Ashby job board
  (only for accounts where you set "ats": {"provider": ..., "token": ...} in the seed file).

Every request checks robots.txt first, sends a plain User-Agent, waits between calls and caches
responses for a day under .cache/. No logins, no LinkedIn, no personal data.
"""
from __future__ import annotations

import hashlib
import json
import time
import urllib.parse
import urllib.request
import urllib.robotparser
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path

from . import config

UA = "telnyx-india-radar/1.0 (+research; firm-level public data)"
CACHE = Path(__file__).resolve().parent.parent / ".cache"
CACHE_TTL = 24 * 3600
PAUSE = 1.5
_robots: dict[str, urllib.robotparser.RobotFileParser] = {}


def _allowed(url: str) -> bool:
    parts = urllib.parse.urlsplit(url)
    base = f"{parts.scheme}://{parts.netloc}"
    rp = _robots.get(base)
    if rp is None:
        rp = urllib.robotparser.RobotFileParser(base + "/robots.txt")
        try:
            rp.read()
        except Exception:
            rp = None  # robots unreachable: be conservative and skip
        _robots[base] = rp
    return bool(rp) and rp.can_fetch(UA, url)


def fetch(url: str) -> bytes | None:
    CACHE.mkdir(exist_ok=True)
    key = CACHE / hashlib.sha1(url.encode()).hexdigest()
    if key.exists() and time.time() - key.stat().st_mtime < CACHE_TTL:
        return key.read_bytes()
    if not _allowed(url):
        print(f"  skip (robots.txt): {url}")
        return None
    try:
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=20) as r:
            body = r.read()
    except Exception as e:  # network errors are expected; the run continues
        print(f"  fetch failed: {url} ({e.__class__.__name__})")
        return None
    key.write_bytes(body)
    time.sleep(PAUSE)
    return body


def classify(headline: str) -> str | None:
    h = headline.lower()
    for ttype, words in config.NEWS_RULES:
        if any(w in h for w in words):
            return ttype
    return None


def news_triggers(account: dict, region: str = "IN", max_items: int = 15) -> list[dict]:
    q = account.get("news_query") or f'"{account["name"].split(" (")[0]}" (voice OR "contact centre" OR "call centre" OR AI OR funding OR TRAI)'
    url = ("https://news.google.com/rss/search?q=" + urllib.parse.quote(f"{q} when:180d")
           + f"&hl=en-{region}&gl={region}&ceid={region}:en")
    body = fetch(url)
    if not body:
        return []
    out = []
    try:
        root = ET.fromstring(body)
    except ET.ParseError:
        return []
    for item in root.iter("item"):
        title = (item.findtext("title") or "").strip()
        ttype = classify(title)
        if not ttype:
            continue
        try:
            date = parsedate_to_datetime(item.findtext("pubDate")).date().isoformat()
        except Exception:
            date = datetime.now(timezone.utc).date().isoformat()
        out.append({"account": account["id"], "date": date, "type": ttype, "title": title,
                    "source": item.findtext("link") or "", "origin": "news_rss"})
        if len(out) >= max_items:
            break
    return out


ATS_URLS = {
    "greenhouse": "https://boards-api.greenhouse.io/v1/boards/{token}/jobs",
    "lever": "https://api.lever.co/v0/postings/{token}?mode=json",
    "ashby": "https://api.ashbyhq.com/posting-api/job-board/{token}",
}


def ats_ai_hiring(account: dict) -> list[dict]:
    ats = account.get("ats")
    if not ats or ats.get("provider") not in ATS_URLS:
        return []
    body = fetch(ATS_URLS[ats["provider"]].format(token=ats["token"]))
    if not body:
        return []
    data = json.loads(body)
    jobs = data.get("jobs", data) if isinstance(data, dict) else data
    titles = [(j.get("title") or j.get("text") or "") for j in jobs]
    hits = [t for t in titles if any(k in t.lower() for k in config.JOB_KEYWORDS)]
    if not hits:
        return []
    return [{"account": account["id"], "date": datetime.now(timezone.utc).date().isoformat(),
             "type": "hiring", "title": f"{len(hits)} open voice / telephony / CX roles, e.g. {hits[0]}",
             "source": ATS_URLS[ats["provider"]].format(token=ats["token"]), "origin": "ats"}]


def collect(accounts: list[dict]) -> list[dict]:
    found = []
    for a in accounts:
        print(f"collecting: {a['name']}")
        found += news_triggers(a, "IN")
        found += ats_ai_hiring(a)
    return found
