"""Link assets/mobile.css (phone layout) into the laboratory pages.

Usage:  python3 -I src/mobile.py [repo dir]
(build_assets.py runs this at the end, so a rebuild keeps the phone layout.)
Run src/build_public.py afterwards.

Puts <link id="mobilecss" rel="stylesheet" href="mobile.css?v=<hash>"> at the
end of <head> in assets/app.html and assets/dash.html (replacing an older
link), then refreshes the ?v= hashes that point at those files: dash.html in
app.html, and app.html in staff.html.
"""
import hashlib, os, re, sys


def ver(data):
    if isinstance(data, str):
        data = data.encode("utf-8")
    return hashlib.sha256(data).hexdigest()[:10]


def link(root):
    A = os.path.join(root, "assets")
    css = open(os.path.join(A, "mobile.css"), "rb").read()
    tag = '<link id="mobilecss" rel="stylesheet" href="mobile.css?v=' + ver(css) + '">'

    def read(p):
        return open(p, encoding="utf-8", newline="").read()

    def write(p, s):
        open(p, "w", encoding="utf-8", newline="").write(s)

    def add(s, name):
        s = re.sub(r'<link id="mobilecss" rel="stylesheet" href="mobile\.css\?v=[0-9a-f]+">', "", s)
        k = s.find("</head>")
        if k < 0:
            raise SystemExit(name + ": </head> not found")
        return s[:k] + tag + s[k:]

    dp, ap, sp = os.path.join(A, "dash.html"), os.path.join(A, "app.html"), os.path.join(root, "staff.html")
    dash = add(read(dp), "dash.html")
    write(dp, dash)
    app = add(read(ap), "app.html")
    app, n = re.subn(r"dash\.src='dash\.html\?v=[0-9a-f]+'", "dash.src='dash.html?v=" + ver(dash) + "'", app)
    if n != 1:
        raise SystemExit("app.html: dash.src not found")
    write(ap, app)
    s, n = re.subn(r"app\.src='assets/app\.html\?v=[0-9a-f]+'", "app.src='assets/app.html?v=" + ver(app) + "'", read(sp))
    if n != 1:
        raise SystemExit("staff.html: app.src not found")
    write(sp, s)
    print("mobile.css linked", tag)


if __name__ == "__main__":
    link(sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
