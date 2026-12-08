"""Fetch the addresses on stdin through the Claude API's web_fetch tool and print each outcome, without page text.

    ANTHROPIC_API_KEY=... python3 -I collect/web_fetch.py < urls.txt > OUT.csv
"""
import csv
import json
import os
import sys
import urllib.request

out = csv.writer(sys.stdout, lineterminator="\n")
out.writerow(["url", "result", "retrieved_at"])
for url in filter(None, map(str.strip, sys.stdin)):
    body = {"model": "claude-opus-5-5", "max_tokens": 3000, "output_config": {"effort": "low"},
            "tools": [{"type": "web_fetch_20260318", "name": "web_fetch", "max_uses": 2,
                       "max_content_tokens": 1500, "use_cache": False}],
            "messages": [{"role": "user", "content": f"Fetch {url} with web_fetch and report exactly what you got: "
                          "the error code, or the first lines of the content. Fetch only that URL."}]}
    req = urllib.request.Request("https://api.anthropic.com/v1/messages", data=json.dumps(body).encode(),
                                 headers={"x-api-key": os.environ["ANTHROPIC_API_KEY"],
                                          "anthropic-version": "2023-06-01", "content-type": "application/json"})
    with urllib.request.urlopen(req, timeout=300) as r:
        blocks = json.load(r)["content"]
    for b in blocks:
        if b["type"] == "web_fetch_tool_result":
            c = b["content"]
            out.writerow([url, c.get("error_code") or "page", c.get("retrieved_at") or ""])
