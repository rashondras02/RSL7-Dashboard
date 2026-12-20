# Regional Soils Laboratory VII dashboard

- `index.html`: public results page. No login. Farmers and the public can search by laboratory number or full name and see summary charts. Reads the shared Google Sheet.
- `staff.html`: staff and admin dashboard with Report Studio. Sign-in through Supabase (admin and user roles).
- `src/public_src.html`: editable source of the public page (logo and staff link are filled in when building `index.html`).

## Publishing files for download
Open `index.html`, find `var DOWNLOADS=[];` and add one line per file, for example
`{label:"Soil fertility map 2026 (PDF)", url:"https://example.org/map.pdf", note:"2.4 MB"}`.
