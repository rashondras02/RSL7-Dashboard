# Regional Soils Laboratory VII dashboard

- `index.html`: public dashboard. Same interface as the staff Dashboard, read-only: no Report Studio, no export, names hidden. Built from the staff file with `python3 src/build_public.py <decoded staff app> index.html`.
- `simple.html`: the earlier lightweight lookup page.
- `staff.html`: staff and admin dashboard with Report Studio. Sign-in through Supabase (admin and user roles).
- `src/public_src.html`: editable source of the public page (logo and staff link are filled in when building `index.html`).

## Publishing files for download
Open `index.html`, find `var DOWNLOADS=[];` and add one line per file, for example
`{label:"Soil fertility map 2026 (PDF)", url:"https://example.org/map.pdf", note:"2.4 MB"}`.
