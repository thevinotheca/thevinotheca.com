# Codex Vinitorum

*In vino, cognitio.*

A personal book of winemakers met — each meeting plotted on a map, filterable by country, region, event, and signal. A sibling to [Codex Vini](/chronicle/codex-vini/) and part of [Vinotheca](/), published from this repository.

The page shows a sample, entered to show the book at work.

## Live site

**[→ Open Codex Vinitorum](/chronicle/codex-vinitorum/)**

## What's inside

The site is organised into three sections:

- **The Book** — sortable, searchable, filterable table of every winemaker in the sample
- **The Atlas** — interactive map (Leaflet + CARTO basemap) with one uniform pin per winemaker
- **The Collection** — six charts visualising the codex: encounters by country, by region, by event, by year, signal distribution, and signal combinations

Each winemaker is recorded with:

- Name, estate, country, region
- Event and date of meeting
- Three optional signals

There is no biography and no rating.

## Signals

The codex does not rate winemakers. Each entry can carry up to three optional signals, each describing the meeting as it was experienced rather than the winemaker:

- **Felt close to** — a sense of personal closeness with the winemaker
- **Memorable encounter** — the meeting itself stood out
- **Stayed with me** — the encounter returned to mind afterwards

Each signal is independently on or off. The three do not combine into a score and do not produce a ranking. A fleuron (❧) marks each signal an entry carries, in a fixed order. Most encounters carry none.

## Files

| File | Purpose |
| --- | --- |
| `index.html` | The main app — self-contained HTML + CSS + JS |
| `winemakers.json` | The sample winemakers, each as a JSON object |
| `regions.json` | Region → lat/lng lookup |
| `docs/` | The About and Signals documents, with their sources |
| `README.md` | This file |

## How to use

Open the [live site](/chronicle/codex-vinitorum/) in any modern browser. Use the filters in The Book panel to narrow by country, region, event, or signal. Click any row to fly the map to that winemaker and open their popup. Click any of the **Reset** buttons or press `Esc` to clear all filters.

To run locally, use a local server (`python3 -m http.server` from the repository root) and open `http://localhost:8000/chronicle/codex-vinitorum/`. The page loads `winemakers.json` and `regions.json` via `fetch()`, which most browsers block under the `file://` protocol — opening `index.html` by double-click will render the layout but show no entries.

## Schema

Every winemaker is a JSON object of this shape:

```json
{
  "id": "stable-slug-of-name",
  "name": "Full Name",
  "estate": "Estate Name",
  "country": "Country",
  "region": "Region",
  "event": "Event where met",
  "date_met": "YYYY-MM-DD",
  "lat": 0.0,
  "lng": 0.0,
  "felt_close_to": false,
  "memorable_encounter": false,
  "stayed_with_me": false
}
```

- `id` — stable slug derived from the name, URL-safe
- `date_met` — ISO date `YYYY-MM-DD`
- `lat` / `lng` — the centroid of the winemaker's region
- `felt_close_to`, `memorable_encounter`, `stayed_with_me` — booleans, each independently optional

## License

All rights reserved.

---

*Jure Skarabot · New York · 2026*

## Part of Vinotheca

One of the works of [Vinotheca](https://thevinotheca.com), a library of wine works, published at https://thevinotheca.com/chronicle/codex-vinitorum/. The works share one repository and one site.
