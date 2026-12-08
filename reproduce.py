#!/usr/bin/env python3
"""Recompute, from data/, every number the paper takes from this repository.

    python3 -I reproduce.py            print the results
    python3 -I reproduce.py --check    compare them with expected.txt; exit 1 on a difference
"""
import csv
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
ANTHROPIC = ["ClaudeBot", "Claude-User", "Claude-SearchBot", "anthropic-ai"]


def table(name):
    with open(DATA / name, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def jsonl(name):
    return [json.loads(line) for line in (DATA / name).read_text(encoding="utf-8").splitlines()]


def share(n, d):
    return f"{n} of {d} ({100 * n / d:.1f}%)"


def results():
    answers = {r["q"]: r["can_fetch"] for r in jsonl("domain_info.jsonl")}
    say = lambda host: "allowed" if answers[host] else "refused"

    yield "Endpoint"
    rows = table("endpoint-hosts.csv")
    same = sum(r["can_fetch_claude_ai"] == r["can_fetch_api_anthropic_com"] for r in rows)
    yield f"  same answer on claude.ai and api.anthropic.com: {same} of {len(rows)} domains"
    first = {}  # the first fetch of each address; an entry covers subdomains, so www. is dropped below
    for r in table("api-fetches.csv"):
        if r["url"].split("/")[2].removeprefix("www.") not in answers:
            continue
        first.setdefault(r["url"], r)
    listed = [r for r in first.values() if not answers[r["url"].split("/")[2].removeprefix("www.")]]
    failed = sum(r["result"] == "url_not_allowed" for r in listed)
    yield f"  refused domains that failed through the API with url_not_allowed: {failed} of {len(listed)}"

    yield "Matching"
    for q in ["thepiratebay.org", "THEPIRATEBAY.ORG", "foo.bar.thepiratebay.org", "xthepiratebay.org",
              "thepiratebay.org.evil.com", "thepiratebay.se", "https://thepiratebay.org",
              "thepiratebay.org:8080", "a b", ".."]:
        yield f"  {q!r}: {say(q)}"

    yield "Surfaces"
    for (surface, result), n in sorted(Counter((r["surface"], r["result"]) for r in table("surfaces.csv")).items()):
        yield f"  {surface}: {result} on {n}"

    yield "Redirects through the API (an answer counts as live unless it is a page stored before 2026-11-11)"
    live = [r for r in table("redirects-api.csv") if r["result"] != "page" or r["retrieved_at"] >= "2026-11-11"]
    kind = lambda a, b: [r for r in live if r["start_can_fetch"] == a and r["target_can_fetch"] in b]
    into = kind("true", ["false"])
    yield f"  allowed into listed, invalid_tool_input: {sum(r['result'] == 'invalid_tool_input' for r in into)} of {len(into)}"
    start = kind("false", ["true", "false"])
    yield f"  listed start, url_not_allowed: {sum(r['result'] == 'url_not_allowed' for r in start)} of {len(start)}"
    ctl = kind("true", ["true"])
    yield f"  allowed into allowed, followed: {sum(r['result'] == 'page' for r in ctl)} of {len(ctl)}"
    yield "  not followed: " + ", ".join(f"{r['start_host']} ({r['result']})" for r in ctl if r["result"] != "page")

    yield "Claude Code"
    rows = table("redirects-claude-code.csv")
    yield f"  redirect into a listed hostname refused at the next call: {sum(r['second_call'] == 'refused by the check' for r in rows)} of {len(rows)}"
    rows = table("claude-code-check.csv")
    yield f"  hostnames refused with the check on: {len({r['host'] for r in rows})}; with the check off:"
    for result, n in sorted(Counter(r["check_off"] for r in rows).items()):
        yield f"    {result}: {n}"

    yield "Stored copy"
    robots = {r["d"]: r for r in jsonl("robots.jsonl")}
    yield (f"  cnn.com: {say('cnn.com')}; robots.txt allows Claude-User: {robots['cnn.com']['allow']['Claude-User']}; "
           f"API copy dated {first['https://www.cnn.com/']['retrieved_at'][:10]}")

    yield "robots.txt in the Tranco top 3,000"
    with open(DATA / "tranco-top3000.csv", encoding="utf-8", newline="") as f:
        top = [r[1] for r in csv.reader(f)]
    read = [robots[d] for d in top if robots[d]["ok"]]
    yield f"  domains: {len(top)}, refused: {sum(not answers[d] for d in top)}, with a readable robots.txt: {len(read)}"
    for name, bots in [("any Anthropic bot", ANTHROPIC), ("ClaudeBot", ["ClaudeBot"]), ("GPTBot", ["GPTBot"])]:
        for label, want in [("listed", False), ("not listed", True)]:
            group = [r for r in read if answers[r["d"]] is want]
            yield f"  disallow {name}, {label}: {share(sum(any(not r['allow'][b] for b in bots) for r in group), len(group))}"

    yield "Category samples"
    for name, files in [("gambling", ["s-gambling", "r-gambling-3001", "r-gambling-20001", "r-gambling-100001"]),
                        ("random adult", ["s-porn"])]:
        hosts = [h for f in files for h in (DATA / "samples" / f"{f}.txt").read_text(encoding="utf-8").split()]
        yield f"  {name}: {sum(not answers[h] for h in hosts)} of {len(hosts)} refused"

    yield "Well-known sites"
    for h in ["pornhub.com", "pornhub.org", "xvideos.com", "xvideos.es", "xhamster.com", "xhamster2.com", "xnxx.com",
              "xnxx.tv", "bestgore.com", "1337x.to", "4chan.org", "liveleak.com", "nyaa.si", "kiwifarms.net", "gab.com", "rt.com",
              "sputniknews.com"]:
        yield f"  {h}: {say(h)}"


if __name__ == "__main__":
    text = "\n".join(results()) + "\n"
    if sys.argv[1:] == ["--check"]:
        if text != (ROOT / "expected.txt").read_text(encoding="utf-8"):
            sys.exit("DIFFERENT from expected.txt; run without --check to see the results")
        print("OK: the results match expected.txt")
    else:
        sys.stdout.write(text)
