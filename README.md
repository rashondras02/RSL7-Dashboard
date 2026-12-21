# Regional Soils Laboratory VII dashboard

- `index.html`: public dashboard. Same interface as the staff Dashboard, read-only: no Report Studio, no export, names hidden. Built from the shared laboratory shell with `python3 -I src/build_public.py assets/app.html index.html`.
- `simple.html`: the earlier lightweight lookup page.
- `staff.html`: staff and admin dashboard with Report Studio. Sign-in through Supabase (admin and user roles). After sign-in it opens `assets/app.html`.
- `assets/`: the laboratory app split into separate files, shared by both pages: `app.html` (shell), `dash.html` (Dashboard), `studio.html` (Report Studio, staff only), `mapdata.json` (map geometry), `xlsx.full.min.js` (SheetJS) and the two zip downloads. Regenerate from a single-file app with `python3 -I src/build_assets.py <app.html>`, then rebuild `index.html` as above.
- `src/public_src.html`: editable source of the public page (logo and staff link are filled in when building `index.html`).

## Publishing files for download
Open `index.html`, find `var DOWNLOADS=[];` and add one line per file, for example
`{label:"Soil fertility map 2026 (PDF)", url:"https://example.org/map.pdf", note:"2.4 MB"}`.

## Years, live refresh and map points

- Year list: Supabase table `rsl_years` (year, Google Sheet id). Anyone can read it; only the administrator account can add, change or remove years (Data source → Years, staff sign-in as admin). Each year's sheet must be shared as "Anyone with the link can view".
- The hub's Pause button stops automatic refresh for that browser tab. "Changes" lists new samples and status changes found since the last refresh (sample codes only, no names).
- `assets/mapdata.json` `pts`: 952 survey sample points used by the fertility maps when no lab samples are on the map.
- After editing files in `assets/` by hand, run `python3 -I src/rehash.py`, then rebuild `index.html`. Do not rerun `build_assets.py` on the old single-file app: it would overwrite these edits.
