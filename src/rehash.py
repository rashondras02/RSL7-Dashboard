"""Refresh the ?v=<hash> on every asset link after editing files in assets/.

Usage:  python3 -I src/rehash.py [repo dir]
Then run:  python3 -I src/build_public.py assets/app.html index.html

Order matters: files that are linked from other files are hashed first
(mapdata.json and mobile.css in dash.html; dash.html, studio.html, mobile.css,
SheetJS and the zips in app.html; app.html in staff.html).
"""
import hashlib, os, re, sys

root = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = os.path.join(root, "assets")


def ver(name):
    return hashlib.sha256(open(os.path.join(A, name), "rb").read()).hexdigest()[:10]


def relink(path, names):
    s = open(path, encoding="utf-8", newline="").read()
    for n in names:
        s, k = re.subn(re.escape(n) + r"\?v=[0-9a-f]+", n + "?v=" + ver(n), s)
        if not k:
            raise SystemExit(os.path.basename(path) + ": no link to " + n)
    open(path, "w", encoding="utf-8", newline="").write(s)


relink(os.path.join(A, "dash.html"), ["mapdata.json", "mobile.css"])
relink(os.path.join(A, "app.html"), ["dash.html", "studio.html", "mobile.css", "xlsx.full.min.js",
                                     "Classification.zip", "Cebu-Bohol-Barangays.zip"])
relink(os.path.join(root, "staff.html"), ["app.html"])
print("hashes refreshed")
