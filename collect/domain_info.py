"""Ask claude.ai's domain_info about the hostnames on stdin: python3 -I collect/domain_info.py OUT.jsonl < hosts.txt"""
import sys, json, time, urllib.request, urllib.parse, os
cache_path = sys.argv[1]
cache = {}
if os.path.exists(cache_path):
    for l in open(cache_path):
        r = json.loads(l); cache[r["q"]] = r
out = open(cache_path, "a")
delay = float(os.environ.get("DELAY", "0.35"))
for line in sys.stdin:
    q = line.strip()
    if not q or q.startswith("#"): continue
    if q in cache:
        r = cache[q]
    else:
        url = "https://claude.ai/api/web/domain_info?domain=" + urllib.parse.quote(q, safe="")
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        for attempt in range(4):
            try:
                with urllib.request.urlopen(req, timeout=20) as resp:
                    body = resp.read().decode(); code = resp.status
                break
            except urllib.error.HTTPError as e:
                body = e.read().decode(errors="replace")[:200]; code = e.code
                if code == 429: time.sleep(10*(attempt+1)); continue
                break
            except Exception as e:
                body = str(e); code = -1; time.sleep(3)
        try: j = json.loads(body)
        except Exception: j = {}
        r = {"q": q, "code": code, "can_fetch": j.get("can_fetch"), "norm": j.get("domain"), "raw": body if not j else None}
        out.write(json.dumps(r) + "\n"); out.flush(); cache[q] = r
        time.sleep(delay)
    print(f'{str(r["can_fetch"]):5} {r["code"]} {q!r} -> {r["norm"]!r}' + (f' RAW={r["raw"][:120]}' if r.get("raw") else ""))
