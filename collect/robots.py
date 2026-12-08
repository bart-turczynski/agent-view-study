"""Read robots.txt for the domains on stdin: cut -d, -f2 data/tranco-top3000.csv | python3 -I collect/robots.py > OUT.jsonl"""
import sys, json, urllib.request, urllib.robotparser, concurrent.futures as cf
doms=[l.strip() for l in sys.stdin if l.strip()]
AGENTS=["ClaudeBot","Claude-User","Claude-SearchBot","anthropic-ai","GPTBot","ChatGPT-User","Googlebot"]
def get(d):
    err="html"
    for host in (d, "www."+d):
        try:
            req=urllib.request.Request(f"https://{host}/robots.txt",headers={"User-Agent":"Mozilla/5.0 (robots research)"})
            with urllib.request.urlopen(req,timeout=15) as r:
                txt=r.read(500000).decode("utf-8","replace")
            if "<html" in txt[:500].lower(): continue
            rp=urllib.robotparser.RobotFileParser(); rp.parse(txt.splitlines())
            named={a: (a.lower() in txt.lower()) for a in AGENTS}
            return {"d":d,"ok":True,"allow":{a: rp.can_fetch(a,f"https://{host}/some/article") for a in AGENTS},"named":named}
        except Exception as e: err=str(e)[:80]
    return {"d":d,"ok":False,"err":err}
with cf.ThreadPoolExecutor(24) as ex:
    for r in ex.map(get,doms): print(json.dumps(r),flush=True)
