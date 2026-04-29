# Vistar DOOH Screen Explorer

Interactive web map of digital out-of-home (DOOH) screens from a Vistar venue export — all 290k+ venues across 211 DMAs and 53 states/territories, filterable, searchable, and clickable through to Google Street View.

**Live site:** https://mason-m-widmer.github.io/vistar-explorer/ <!-- update after first Pages build -->

## What it does

- Renders every screen from the venue export on a clustered Leaflet map (Voyager basemap from Carto, no API key required).
- Color-codes markers by top-level venue category (Retail, Entertainment, Transit, Outdoor, etc.).
- Sidebar filters: state, DMA, venue type, media owner, format support (video / static / audio).
- Free-text search across venue name, address, and zip code.
- **Radius search:** enter a zip code or address and a mile radius — the map auto-zooms, draws the search circle, and filters to only venues inside it. Each marker's popup also shows distance from the search center. Zip lookups are instant against a local zip-centroid table; addresses fall back to OpenStreetMap's Nominatim geocoder.
- Every popup links straight to **Google Street View** at the venue's exact coordinates and to a regular **Google Maps** view.

## Files

| File | Purpose |
|---|---|
| `index.html` | Self-contained app (Leaflet + Leaflet.markercluster, vanilla JS, no build step). |
| `venues.js` | Compact JSON data file (~37 MB) — venue rows + lookup tables for venue type / media owner / state / DMA + per-zip centroid map. Loaded as a `<script>` so it works from `file://` without CORS hassle. |
| `build_venues.py` | Script to regenerate `venues.js` from a fresh Vistar CSV export. |

The raw CSV export (`plan_venues_export.csv`) is **not committed** — it's the proprietary source data. Re-run the build script with a new export to refresh `venues.js`.

## Running locally

Just open `index.html` in a browser. No server, no build step, no API key.

The first paint takes ~5–15 seconds because it's clustering 290k markers; after that, panning, zooming, and filtering are responsive.

## Regenerating data from a new CSV export

```bash
python build_venues.py path/to/plan_venues_export.csv
```

Outputs `venues.js` next to `index.html`.

## Notes

- **Tiles:** uses Carto Voyager (`basemaps.cartocdn.com`) instead of OSM's tile servers directly to avoid 403s on heavy use.
- **Geocoding:** zip lookups are local (covers every zip with screens — currently ~17.6k); free-form address lookups use Nominatim, which has a 1 req/sec rate limit. Don't bulk-geocode through it.
- **Coordinate precision:** lat/lng rounded to 5 decimals (~1 meter) to keep the data file small without affecting Street View accuracy.
