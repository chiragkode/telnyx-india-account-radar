# India account radar for Telnyx's founding AE + FDE pod

A territory tool for the Founding Account Executive, India role at Telnyx. It ranks 49 Indian accounts (NBFCs and insurers, banks, digital natives, voice AI platforms, BPOs, healthcare firms and GCCs) on fit and timing for Telnyx voice, SIP and voice AI infrastructure, then gives each one:

- the first workload the pod would land (for example an AI agent for EMI reminders, or second-carrier India traffic for a voice AI platform)
- what the AE does and what the Forward Deployed Engineer does
- the current voice vendor where a public source names it, and how to play it
- dated public triggers with links, including the TRAI rules on A2P calls of July and September 2026
- usage maths: first-workload ARR and what Tier 1 is worth at maturity

Weights, the blended rate per minute and the share of minutes moved are sliders, so the ranking can be argued with live.

Live page: https://chiragkode.github.io/telnyx-india-account-radar/

Built by Chirag Kode from public, firm-level data as an application project. Not affiliated with or endorsed by Telnyx.

## Run it

```
python3 -m radar.build                    # offline, from data/seed_accounts.json
python3 -m radar.build --today 2026-12-10 # pin the scoring date
python3 -m radar.build --live             # also pull fresh news and public job posts
```

Needs only Python 3.9+ standard library. Writes `data/radar.json`, `data/radar.csv`, `site/index.html` and `index.html`.

## Files

| File | What it holds |
|---|---|
| `data/seed_accounts.json` | 49 accounts, verified triggers with sources, sector-wide regulatory triggers |
| `radar/config.py` | Weights, segment fit, volume bands, incumbent notes, workloads, personas, trigger half-life |
| `radar/score.py` | Scoring, trigger decay, usage ARR, ranking into Tier 1 / Named / Watch |
| `radar/collectors.py` | Optional live collectors: Google News RSS per account, public ATS job boards |
| `radar/build.py` | Builds the JSON, CSV and the single-file dashboard |
| `radar/template.html` | The dashboard (vanilla JS, no build step) |
| `docs/PLAN.md` | 90 days for the founding India pod |

## Scoring

Score = workload fit 25 + voice volume 20 + timing 20 + displacement 15 + AI maturity 10 + cycle speed 5 + reference value 5. Each trigger halves in value every 120 days, capped. Top 10 = Tier 1, next 30 = Named, the rest = Watch, mirroring the job post's "30-40 named accounts narrowing to about 10 Tier 1".

## Data rules

- Public firm-level sources only: company press, news, vendor case studies, regulator releases, public job boards.
- No LinkedIn scraping and no personal contact data. Personas are job titles only.
- Volume bands and per-minute rates are planning assumptions, not reported figures or Telnyx pricing.
- Which Telnyx products can be sold domestically in India, and on what licence, has to be confirmed with Telnyx; the radar does not assume it.

## Next steps with real data

1. Swap the planning rate for Telnyx's India rate card.
2. Replace volume bands with CRM and traffic data.
3. Add CRM fields (stage, last touch) and feed won/lost back into the weights.
