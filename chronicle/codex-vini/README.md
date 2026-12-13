# Codex Vini

*In vino veritas.*

An interactive personal wine atlas — wines plotted on a map, filterable by country, region, grape, colour, and rating. A sibling to [The Vineyard Atlas](/library/maps/vineyard-atlas/) and part of [Vinotheca](/), published from this repository.

The page shows a sample of sixteen wines, entered to show the book at work.

## Live site

**[→ Open Codex Vini](/chronicle/codex-vini/)**

## What's inside

The site is organised into three sections:

- **The Book** — sortable, searchable, filterable table of every wine in the sample
- **The Atlas** — interactive map (Leaflet + CARTO basemap) with one pin per wine, sized by rating and coloured by grape variety
- **The Collection** — eight charts visualising the codex: rating distribution, colour share, vintage distribution, all countries / regions / grapes, and average rating broken down by country and by grape

Plus:

- **Cross-linked filters** — clicking any filter updates both the map and the table simultaneously; rating buttons let you isolate a single score
- **Documents dropdown** — about, how-to, the 101 TasteRank grape profiles, and 57 Soul of Wine regional terroir profiles, all built into the page

Each wine is tagged with:
- Producer, wine name, vintage, rating (0–10 scale), date tasted
- Country and region (pinned to a geographic centroid)
- Grape variety or named blend — drawn from a taxonomy of the 101 [TasteRank](https://tasterank.com/) varieties plus named wine categories (Bordeaux Blend, Barolo, Brunello di Montalcino, Châteauneuf-du-Pape Blend, etc.)
- Wine colour / style (red, white, rosé, sparkling)

## Files

| File | Purpose |
|---|---|
| `index.html` | The main app — self-contained HTML + CSS + JS |
| `wines.json` | The sample of sixteen wines, each as a JSON object |
| `grape_profiles.json` | One-paragraph reference for each of the 101 TasteRank grape varieties |
| `region_profiles.json` | Terroir profile (climate, soils, varieties, winemaking, history) for 57 regions, from Soul of Wine |
| `README.md` | This file |

## How to use

Open the [live site](/chronicle/codex-vini/) in any modern browser. Use the filters in the left panel to narrow by country, grape, colour, or rating. Click any pin on the map for a full wine card. Click any row in The Book to fly the map to that wine. Click any of the **Reset** buttons or press `Esc` to clear all filters and return the map to its default Europe view.

To run locally, use a local server (`python3 -m http.server` from the repository root) and open `http://localhost:8000/chronicle/codex-vini/`. The page loads `wines.json` and its profile files via `fetch()`, which most browsers block under the `file://` protocol — opening `index.html` by double-click will render the layout but show zero wines.

## Schema

Every wine is a JSON object of this shape:

```json
{
  "id": "clos-des-papes-cdp-2007",
  "producer": "Clos Des Papes",
  "wine": "Châteauneuf-du-Pape",
  "vintage": "2007",
  "country": "France",
  "region": "Southern Rhône",
  "grape": "Châteauneuf-du-Pape Blend",
  "color": "red",
  "rating": 10.0,
  "date_tasted": "2025-09-26",
  "lat": 44.056,
  "lng": 4.832
}
```

- `id` — stable slug of `producer-wine-vintage`, URL-safe
- `vintage` — four-digit year or `"NV"` (non-vintage)
- `grape` — a TasteRank variety, a named blend, or an additional variety
- `color` — one of `red`, `white`, `rosé`, `sparkling`
- `rating` — number, one decimal, 0–10
- `date_tasted` — ISO date `YYYY-MM-DD`
- `lat` / `lng` — the centroid of the wine's region

## Taxonomy philosophy

Wines are categorized by **a single grape/category field**, where grape varieties and named wine categories sit as peers. A Barolo is tagged `"Barolo"` (not decomposed to `"Nebbiolo"`). A Châteauneuf-du-Pape is tagged `"Châteauneuf-du-Pape Blend"` (not `"Grenache"`). A varietal Grenache from Gredos is tagged `"Grenache"`. This matches how sommeliers, wine lists, and retail actually organize wine — the named wine is its own identity, not a derivative of its dominant grape.

Borderline cases are handled individually.

## About

This project grew out of 20+ years of wine collecting and tasting. It is a personal reference tool.

The grape reference draws on my [TasteRank Grape Variety Reference](/library/inquiries/grape-affinities/), which provides one-paragraph profiles of 101 varieties. The regional terroir profiles draw on my [Soul of Wine](/library/inquiries/soul-of-wine/) project.

## License

All rights reserved.

---

*Jure Skarabot · New York · 2026*

## Part of Vinotheca

One of the works of [Vinotheca](https://thevinotheca.com), a library of wine works, published at https://thevinotheca.com/chronicle/codex-vini/. The works share one repository and one site.
