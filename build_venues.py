"""
Build venues.js from a Vistar 'plan_venues_export.csv'.

Usage:
    python build_venues.py [path/to/plan_venues_export.csv]

If no path given, looks for plan_venues_export.csv in the current directory.
Writes venues.js next to the input.
"""
import csv
import json
import os
import sys
from collections import defaultdict


def main():
    src = sys.argv[1] if len(sys.argv) > 1 else "plan_venues_export.csv"
    if not os.path.exists(src):
        print(f"ERROR: {src} not found.")
        sys.exit(1)

    venue_types, media_owners, states, dmas = {}, {}, {}, {}

    def idx(d, key):
        key = key or ""
        if key not in d:
            d[key] = len(d)
        return d[key]

    rows = []
    zip_points = defaultdict(lambda: [0.0, 0.0, 0])
    skipped = 0

    with open(src, "r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for row in reader:
            lat_str = (row.get("Latitude") or "").strip()
            lng_str = (row.get("Longitude") or "").strip()
            if not lat_str or not lng_str:
                skipped += 1
                continue
            try:
                lat = round(float(lat_str), 5)
                lng = round(float(lng_str), 5)
            except ValueError:
                skipped += 1
                continue

            vt = idx(venue_types, row.get("Venue Type"))
            mo = idx(media_owners, row.get("Media Owner"))
            st = idx(states, row.get("State"))
            dma = idx(dmas, row.get("DMA"))

            flags = 0
            if (row.get("Video Supported") or "") == "TRUE": flags |= 1
            if (row.get("Static Supported") or "") == "TRUE": flags |= 2
            if (row.get("Audio Supported") or "") == "TRUE": flags |= 4

            def safe_int(v):
                try: return int(v)
                except: return 0

            zip5 = (row.get("Zip Code") or "").strip()[:5]
            rows.append([
                lat, lng, vt, mo, st, dma,
                row.get("Venue Name") or "",
                row.get("Address") or "",
                zip5,
                row.get("Creative Specs") or "",
                flags,
                safe_int(row.get("Min Duration")),
                safe_int(row.get("Max Duration")),
            ])

            if zip5 and zip5.isdigit() and len(zip5) == 5:
                zp = zip_points[zip5]
                zp[0] += lat; zp[1] += lng; zp[2] += 1

    zip_centroids = {
        z: [round(slat / n, 5), round(slng / n, 5), n]
        for z, (slat, slng, n) in zip_points.items()
    }

    def rev(d):
        out = [None] * len(d)
        for k, v in d.items():
            out[v] = k
        return out

    data = {
        "vt": rev(venue_types),
        "mo": rev(media_owners),
        "st": rev(states),
        "dma": rev(dmas),
        "rows": rows,
        "zips": zip_centroids,
    }

    out_path = os.path.join(os.path.dirname(src) or ".", "venues.js")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("window.VENUE_DATA = ")
        json.dump(data, f, separators=(",", ":"), ensure_ascii=False)
        f.write(";")

    size_mb = os.path.getsize(out_path) / 1024 / 1024
    print(f"Wrote {out_path}: {size_mb:.1f} MB")
    print(f"Rows: {len(rows):,}  Skipped: {skipped}")
    print(f"Venue types: {len(venue_types)}  Owners: {len(media_owners)}  States: {len(states)}  DMAs: {len(dmas)}")
    print(f"Zip centroids: {len(zip_centroids):,}")


if __name__ == "__main__":
    main()
