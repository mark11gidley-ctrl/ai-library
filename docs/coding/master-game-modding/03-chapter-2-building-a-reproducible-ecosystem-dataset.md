# Chapter 2: Building a Reproducible Ecosystem Dataset


A study is only as good as its dataset, and a dataset is only useful if someone else can get exactly the same one. This chapter builds Tinkerton Lab's collector: a client that identifies itself, stays under the rate limit, re-fetches only what changed, and writes a snapshot whose hash you can print in a paper.

## 2.1 What a record holds

Decide the record before you write the collector. For each mod, Tinkerton Lab keeps:

| Field | Meaning | Why the study needs it |
| --- | --- | --- |
| `id` | Stable mod id | Joins everything else |
| `author` | Author account (pseudonymised before publishing) | Chapter 3's author reach |
| `category` | The site's category | Grouping, and Chapter 11's labels |
| `created`, `last_update` | Days since the game's 1.0 release | Chapter 4's survival analysis |
| `deps` | Mod ids this mod requires | Chapter 3's dependency graph |
| `description` | Short text the author wrote | Chapter 11's text model |
| `installs` | Install count at collection time | Weighting and ranking |
| `declared` | Capabilities the manifest asks for | Chapter 7's audit |

Two habits matter more than the exact fields. First, store times as numbers relative to a fixed event (here, days since 1.0) or as UTC timestamps, never as local dates in mixed formats. Second, store what the site said, unchanged, and do all cleaning in code you keep. If you clean by hand in a spreadsheet, nobody can repeat it, including you.

## 2.2 The generator

Real studies collect from real sites. This book generates its ecosystem so that every reader has the same data and so that we know the truth behind it. `tinklab/ecosystem.py` (Appendix D) creates 300 mods from a seed. Twelve of them are libraries created in the first two months, and other mods depend on them with **preferential attachment**: a library that already has many dependents is more likely to gain another, which is how real ecosystems end up with a few giants. Authors follow a Zipf-like spread, so a few write many mods and most write one or two. Each mod gets a script, a maintenance history, an install count, and a hidden truth: whether the 2.0 update broke it.

Generated data is not evidence about real games. Its job is to make the methods checkable. When a later chapter says a method finds 96% of conflicts, that is measured against a truth we planted, and the useful lesson is how and why it misses the other 4%.

## 2.3 A polite client

Mod sites serve players first. A collector that ignores that gets blocked, and deserves to. The client below follows five rules:

1. **Identify yourself** with a User-Agent that names the tool and how to reach you. Modrinth's documentation, for example, requires a uniquely identifying User-Agent and warns that generic ones that only name an HTTP library are more likely to be blocked.
2. **Pace yourself.** Wait between requests even when the server allows more.
3. **Read the rate-limit headers** and slow down before the limit, rather than hitting it and backing off. Many APIs report the limit, how many requests remain, and when the window resets, as headers such as `X-Ratelimit-Limit`, `X-Ratelimit-Remaining` and `X-Ratelimit-Reset`.
4. **Honour 429 and Retry-After.** If the server says slow down, wait as long as it asks.
5. **Do not fetch what has not changed.** Send the `ETag` you saved last time in `If-None-Match`; the server answers `304 Not Modified` without a body.

`FakeRepository` behaves like a typical mod-site API so the client can be tested without touching a real server. It refuses anonymous clients, pages its results, enforces a per-minute limit with a simulated clock, and supports ETags.

```python
"""Collecting ecosystem data politely: a fake mod repository API and a client
that identifies itself, respects rate limits, caches with ETags and snapshots."""
import hashlib
import json


class FakeRepository:
    """Behaves like a typical mod-site API: pages of results, a per-minute
    rate limit reported in headers, ETags, and 429 when you go too fast."""

    def __init__(self, mods, limit_per_minute=60, page_size=50):
        self.mods = mods
        self.limit = limit_per_minute
        self.page_size = page_size
        self.clock = 0.0               # seconds; the client advances it
        self.window_start = 0.0
        self.used = 0
        self.log = []                  # every request the server saw

    def get(self, path, headers):
        self.log.append(path)
        if not headers.get("User-Agent") or "/" not in headers["User-Agent"]:
            return 403, {}, {"error": "identify your client"}
        if self.clock - self.window_start >= 60:
            self.window_start, self.used = self.clock, 0
        reset = int(60 - (self.clock - self.window_start))
        if self.used >= self.limit:
            return 429, {"Retry-After": str(reset)}, {"error": "slow down"}
        self.used += 1
        rl = {"X-Ratelimit-Limit": str(self.limit),
              "X-Ratelimit-Remaining": str(self.limit - self.used),
              "X-Ratelimit-Reset": str(reset)}
        if path.startswith("/mods?page="):
            page = int(path.split("=")[1])
            chunk = self.mods[page * self.page_size:(page + 1) * self.page_size]
            body = {"ids": [m["id"] for m in chunk],
                    "next": page + 1 if chunk and (page + 1) * self.page_size < len(self.mods) else None}
        else:
            mod_id = path.rsplit("/", 1)[1]
            m = next(x for x in self.mods if x["id"] == mod_id)
            body = {k: m[k] for k in ("id", "name", "author", "category", "created",
                                      "last_update", "deps", "description",
                                      "installs", "declared")}
        etag = hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()[:16]
        if headers.get("If-None-Match") == etag:
            return 304, {**rl, "ETag": etag}, None
        return 200, {**rl, "ETag": etag}, body


class PoliteClient:
    def __init__(self, server, agent, cache=None, min_interval=0.2):
        self.server = server
        self.agent = agent              # e.g. "tinklab/0.4 (study of mod ecosystems)"
        self.cache = cache if cache is not None else {}   # path -> (etag, body)
        self.min_interval = min_interval
        self.stats = {"requests": 0, "not_modified": 0, "waited_s": 0, "429": 0}

    def get(self, path):
        while True:
            headers = {"User-Agent": self.agent}
            if path in self.cache:
                headers["If-None-Match"] = self.cache[path][0]
            self.server.clock += self.min_interval      # never hammer the server
            status, h, body = self.server.get(path, headers)
            self.stats["requests"] += 1
            if status == 429:
                wait = int(h["Retry-After"]) + 1
                self.stats["429"] += 1
                self.stats["waited_s"] += wait
                self.server.clock += wait
                continue
            if status not in (200, 304):
                raise RuntimeError(f"{path}: HTTP {status} {body}")
            # Slow down before the limit, rather than waiting for a 429.
            # A 304 still counts against the limit.
            if int(h["X-Ratelimit-Remaining"]) == 0:
                wait = int(h["X-Ratelimit-Reset"]) + 1
                self.stats["waited_s"] += wait
                self.server.clock += wait
            if status == 304:
                self.stats["not_modified"] += 1
                return self.cache[path][1]
            self.cache[path] = (h["ETag"], body)
            return body

    def crawl(self):
        ids, page = [], 0
        while page is not None:
            body = self.get(f"/mods?page={page}")
            ids += body["ids"]
            page = body["next"]
        return [self.get(f"/mods/{i}") for i in ids]


def snapshot(records, path):
    """Write one JSON object per line, sorted, and return the file's SHA-256 so
    a paper can name exactly which data it used."""
    lines = [json.dumps(r, sort_keys=True) for r in sorted(records, key=lambda r: r["id"])]
    data = ("\n".join(lines) + "\n").encode()
    with open(path, "wb") as f:
        f.write(data)
    return hashlib.sha256(data).hexdigest()
```

Note two details. A `304` still counts against the rate limit, so the client checks the remaining count on every answer, not only on full ones; an earlier version of this module checked only full answers and ran into five 429 errors on its second crawl. And the snapshot is written sorted, one record per line, so the same records always produce the same bytes and the same hash.

## 2.4 Crawling Tinkerton 3

```python
import os, tempfile
from tinklab import ecosystem, collect

mods = ecosystem.generate()
server = collect.FakeRepository(mods, limit_per_minute=60)

# An anonymous client is refused.
try:
    collect.PoliteClient(server, agent="").crawl()
except RuntimeError as e:
    print("anonymous:", e)

client = collect.PoliteClient(server, agent="tinklab/0.4 (ecosystem study; contact in README)")
records = client.crawl()
print("first crawl:", len(records), "mods,", client.stats)
print("simulated time: %.0f minutes" % (server.clock / 60))

# A week later: the same client, same cache. Unchanged records cost a 304.
start = server.clock
client.stats = {k: 0 for k in client.stats}
records2 = client.crawl()
print("second crawl:", client.stats)

out = os.path.join(tempfile.mkdtemp(), "tinkerton3-2026-12-25.jsonl")
print("snapshot sha256:", collect.snapshot(records2, out)[:16], "...")
```

Running it prints:

```
Output
anonymous: /mods?page=0: HTTP 403 {'error': 'identify your client'}
first crawl: 300 mods, {'requests': 306, 'not_modified': 0, 'waited_s': 244, '429': 0}
simulated time: 5 minutes
second crawl: {'requests': 306, 'not_modified': 306, 'waited_s': 245, '429': 0}
snapshot sha256: 9ae1d3525420540d ...
```

The first crawl fetched 6 index pages and 300 records. At 60 requests a minute, it spent 244 simulated seconds waiting at the limit, never once receiving a 429. The second crawl made the same 306 requests, but every one came back `304`, so the server sent no bodies at all. On a real site with large records, that is the difference between a crawl the site barely notices and one it has to pay for.

## 2.5 Snapshots and provenance

The hash at the end, `9ae1d352...`, identifies the snapshot exactly. Put it in your paper next to the collection date, and publish the snapshot itself if the site's terms and the authors' privacy allow. If they do not, publish the collector and the hash, so that anyone with the same access can check they have the same data.

Keep a short provenance record with every snapshot:

```
snapshot:   tinkerton3-2026-12-25.jsonl
sha256:     9ae1d3525420540d...
collected:  2026-12-25, tinklab 0.4, 306 requests, 60/minute limit
source:     Tinkerton 3 mod repository API, page size 50
excluded:   none
```

## 2.6 Cleaning without losing the raw data

Real data needs cleaning. Version strings come as `1.2`, `v1.2.0` and `1.2.0-beta`; dependency names change case; dates come in two formats from two API versions; deleted mods leave dangling dependency ids. Three rules keep cleaning honest:

1. **Never edit the snapshot.** Cleaning is a function from the raw snapshot to a clean table, run every time.
2. **Count what each rule changes.** "Normalised 412 version strings; dropped 3 dependency ids that point to deleted mods" belongs in the paper.
3. **Keep the oddities.** A mod that depends on itself or a release date before the game existed is a data error or a story. Look at it before you drop it.

## 2.7 Pseudonymising authors

Author names are personal data, and most analyses only need to know which mods share an author. Replace each name with a keyed hash: the same name always maps to the same id, but without the key nobody can reverse it by hashing a list of known names. Python's `hmac` module does this in one line, and Exercise 2.2 asks you to write it.

## Exercises

1. Add an exponential backoff to `PoliteClient` for server errors (HTTP 500 to 599): wait 1, 2, 4 and 8 seconds of simulated time, then give up. Test it with a server that fails the first three times it is asked for one path.
2. Write `pseudonymise(records, key)` that replaces every author name with the first 10 hex digits of an HMAC-SHA256 of the name, keyed by `key`. Show that two mods by the same author still share an id and that changing the key changes every id.
3. The crawl takes over four simulated minutes because of the rate limit. Estimate how long a crawl of 50,000 mods would take under Modrinth's documented limit of 300 requests per minute, with one request per record and pages of 100, and say whether an ETag-based re-crawl changes that estimate.
