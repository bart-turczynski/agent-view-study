# agent-view-study

Data and scripts behind the results that the paper "What Claude will not fetch" takes from the agent-view project: how the `domain_info` endpoint and Claude's blocklist behave, the category samples, and the robots.txt comparison in the Tranco top 3,000. The paper, its main run and its other data are in [claude-api-domain-info-study](https://gitlab.com/bart-turczynski/claude-api-domain-info-study).

## Reproduce

Python 3.9 or later, no packages:

```
shasum -a 256 -c SHA256SUMS
python3 -I reproduce.py --check
```

`reproduce.py` recomputes the numbers from `data/`. Without `--check` it prints them.

One result is reported only: the endpoint refused 0 of 150 live phishing hostnames, sampled from the [OpenPhish](https://openphish.com) feed and asked on 2026-10-31. OpenPhish's terms do not allow sharing its data, so the hostnames and their answers are not published.

## Replicate

The scripts in `collect/` ask again. Fresh answers are a replication, not a reproduction: the blocklist and the web change, so results may differ.

## Data

| File | What it holds | Date |
|---|---|---|
| `domain_info.jsonl` | The endpoint answers, asked on claude.ai, without those for the phishing sample: `q` is the input, `can_fetch` the answer | 2026-10-31 |
| `tranco-top3000.csv` | The first 3,000 rows of the Tranco list of that day | 2026-10-31 |
| `robots.jsonl` | Whether each site's robots.txt allows seven bots on `/some/article`, read with Python's `urllib.robotparser` | 2026-10-31 |
| `samples/` | Hostnames of the category samples | 2026-10-31 |
| `endpoint-hosts.csv` | Four domains asked on both claude.ai and api.anthropic.com | 2026-10-31 |
| `surfaces.csv` | The result for listed domains in the API, the desktop app and claude.ai, and claude.ai's error for a robots.txt refusal | 2026-10-31 |
| `api-fetches.csv` | Outcomes of single fetches through the API | 2026-10-31 |
| `redirects-api.csv` | Outcomes of fetches of redirecting hostnames through the API | 2026-11-11 |
| `redirects-claude-code.csv` | The same in Claude Code, for redirects into listed hostnames | 2026-11-11 |
| `claude-code-check.csv` | Hostnames that Claude Code refused, fetched again with its blocklist check off | 2026-11-28 to 2026-12-04 |

The tables hold outcomes only. The pages and the sessions they came from are not published. `endpoint-hosts.csv`, the app rows of `surfaces.csv` and the Claude Code tables were recorded from interactive tools, so no script here collects them.

## Licenses

Code: MIT (`LICENSE`). Data: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), except third-party lists, which keep their sources' terms: the [Tranco list](https://tranco-list.eu), and the hostnames in `samples/`, drawn from the [StevenBlack hosts](https://github.com/StevenBlack/hosts) lists (gambling, adult).
