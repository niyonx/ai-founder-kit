#!/usr/bin/env python3
"""Find real complaints about a problem. No account, no key. Standard library only.
Usage: find.py --apps "search one;search two" --talk "phrase one;phrase two" [--sites freelancing,parenting] [--country us]
App Store reviews (1-3 stars), Hacker News comments and Stack Exchange questions, last 24 months."""
import argparse, concurrent.futures as cf, gzip, html, json, re, time, urllib.parse as up, urllib.request as ur
from datetime import datetime, timedelta, timezone
A = argparse.ArgumentParser(); A.add_argument("--apps", default=""); A.add_argument("--talk", default="")
A.add_argument("--sites", default=""); A.add_argument("--country", default="us"); a = A.parse_args()
CUT = datetime.now(timezone.utc) - timedelta(days=730); problems = []
def get(u):
    try:
        r = ur.urlopen(ur.Request(u), timeout=15); b = r.read()
        return (gzip.decompress(b) if b[:2] == b"\x1f\x8b" else b).decode("utf8", "replace")
    except Exception as e: problems.append(f"{up.urlparse(u).netloc}: {e}"); return ""
def js(u):
    try: return json.loads(get(u) or "{}")
    except ValueError: return {}
def split(s): return [x.strip() for x in s.split(";") if x.strip()]
def clean(s): return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()
apps = {}
for q in split(a.apps)[:4]:
    for r in js(f"https://itunes.apple.com/search?term={up.quote(q)}&entity=software&country={a.country}&limit=8").get("results", []):
        if r.get("userRatingCount", 0) >= 20: apps[r["trackId"]] = r
apps = sorted(apps.values(), key=lambda r: -r["userRatingCount"])[:12]
def feed(i, p):
    for n in range(2):  # Apple's feed sometimes answers empty the first time
        e = js(f"https://itunes.apple.com/{a.country}/rss/customerreviews/page={p}/id={i}/sortby=mostrecent/json").get("feed", {}).get("entry", [])
        e = e if isinstance(e, list) else [e]
        if e or p > 1: return e
        time.sleep(.6 * (n + 1))
    return []
def page_reviews(i):  # the public app page: about 10 reviews, used when the feed is empty
    m = re.search(r'<script[^>]*id="serialized-server-data"[^>]*>(.*?)</script>', get(f"https://apps.apple.com/{a.country}/app/id{i}?see-all=reviews"), re.S)
    out = {}
    def walk(o):
        if isinstance(o, dict):
            if "contents" in o and "rating" in o: out[o.get("id")] = (o["date"][:10], int(o["rating"]), f"{o.get('title','')}. {o['contents']}")
            for v in o.values(): walk(v)
        elif isinstance(o, list):
            for v in o: walk(v)
    try: walk(json.loads(m.group(1))) if m else None
    except (ValueError, KeyError): pass
    return list(out.values())
def reviews(app):
    out = []; i = app["trackId"]
    for p in (1, 2, 3, 4):
        e = feed(i, p)
        out += [(x["updated"]["label"][:10], int(x["im:rating"]["label"]), x["title"]["label"] + ". " + x["content"]["label"]) for x in e if "im:rating" in x]
        if len(e) < 50: break
    if not out: out = page_reviews(i)
    return app, len(out), [r for r in out if r[1] <= 3 and r[0] >= CUT.date().isoformat() and len(r[2]) > 60]
print("# APP STORE: low reviews from people already using an app for this")
with cf.ThreadPoolExecutor(5) as ex:
    for app, seen, low in ex.map(reviews, apps):
        print(f"\n## {app['trackName']} | {app['userRatingCount']} ratings | {app.get('formattedPrice','?')} | {app['trackViewUrl'].split('?')[0]}\nrecent reviews read: {seen}, low and useful: {len(low)}")
        for d, s, t in low[:14]: print(f"- {d} {s}* {clean(t)[:420]}")
print("\n# HACKER NEWS")
for q in split(a.talk)[:4]:
    for h in js(f"https://hn.algolia.com/api/v1/search?query={up.quote(q)}&tags=(comment,ask_hn)&numericFilters=created_at_i>{int(CUT.timestamp())}&hitsPerPage=6").get("hits", []):
        print(f"- {h['created_at'][:10]} {h['author']} https://news.ycombinator.com/item?id={h['objectID']} {clean(h.get('comment_text') or h.get('title'))[:380]}")
print("\n# STACK EXCHANGE")
for s in [x.strip() for x in a.sites.split(",") if x.strip()][:3]:
    for q in split(a.talk)[:2]:
        for h in js(f"https://api.stackexchange.com/2.3/search/advanced?order=desc&sort=relevance&q={up.quote(q)}&site={s}&pagesize=5&fromdate={int(CUT.timestamp())}").get("items", []):
            print(f"- {datetime.fromtimestamp(h['creation_date'], timezone.utc).date()} {h['owner'].get('display_name','?')} {h['link']} {clean(h['title'])} ({h['view_count']} views)")
        time.sleep(.3)
if problems: print("\n# COULD NOT OPEN\n" + "\n".join(sorted(set(problems))[:8]))
