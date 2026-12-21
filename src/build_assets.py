"""Split the laboratory app into separate static files under assets/.

Usage:  python3 -I src/build_assets.py <app.html> [repo dir]

<app.html> is the single-file laboratory app (the page staff.html used to carry
as a base64 bundle). It may also be an old staff.html that still contains the
bundle. The script writes:

  assets/app.html              laboratory shell (header, data hub, iframes)
  assets/dash.html             Dashboard (shared by staff.html and index.html)
  assets/studio.html           Report Studio (staff only)
  assets/mapdata.json          map geometry, fetched by the Dashboard
  assets/xlsx.full.min.js      SheetJS, loaded by the shell
  assets/Classification.zip    download behind "Soil classification" button
  assets/Cebu-Bohol-Barangays.zip   download behind the boundaries button

and points staff.html at assets/app.html. Every URL carries ?v=<content hash>
so browsers pick up new versions. assets/mobile.css (phone layout) is not
generated: it is kept as is and linked by src/mobile.py at the end.
Run src/build_public.py afterwards.
"""
import base64, hashlib, os, re, sys

src = sys.argv[1]
root = sys.argv[2] if len(sys.argv) > 2 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = os.path.join(root, "assets")
os.makedirs(A, exist_ok=True)

h = open(src, encoding="utf-8").read()
m = re.search(r'<script type="application/octet-stream" id="bundle">(.*?)</script>', h, re.S)
if m:
    h = base64.b64decode(m.group(1).strip()).decode("utf-8")


def ver(data):
    if isinstance(data, str):
        data = data.encode("utf-8")
    return hashlib.sha256(data).hexdigest()[:10]


def save(name, data):
    p = os.path.join(A, name)
    if isinstance(data, str):
        open(p, "w", encoding="utf-8", newline="").write(data)
    else:
        open(p, "wb").write(data)
    print("%-28s %10d bytes" % ("assets/" + name, os.path.getsize(p)))
    return name + "?v=" + ver(data)


def one(pattern, text, flags=0):
    found = list(re.finditer(pattern, text, flags))
    if len(found) != 1:
        raise SystemExit("expected one match for %r, found %d" % (pattern[:60], len(found)))
    return found[0]


# Guard for pages that only work inside the signed-in laboratory (or the public page).
def guard(test):
    return ("<script>try{if(!(" + test + "))throw 0}catch(e){location.replace(new URL('../staff.html',location.href))}</script>")


# ---- 1. SheetJS ---------------------------------------------------------
x = one(r"<script>(/\*! xlsx\.js \(C\) 2013-present SheetJS.*?)</script>", h, re.S)
xlsx_url = save("xlsx.full.min.js", x.group(1))
h = h[:x.start()] + '<script src="' + xlsx_url + '"></script>' + h[x.end():]

# ---- 2. zip downloads ---------------------------------------------------
for fn, name in (("getClasses", "Classification.zip"), ("getBoundaries", "Cebu-Bohol-Barangays.zip")):
    z = one(r"window\." + fn + r"=function\(\)\{.*?atob\((['\"])([A-Za-z0-9+/=]+)\1\).*?revokeObjectURL\(a\.href\),30000\)\};", h, re.S)
    url = save(name, base64.b64decode(z.group(2)))
    h = (h[:z.start()] + "window." + fn + "=function(){const a=document.createElement('a');a.download='" + name +
         "';a.href='" + url + "';document.body.append(a);a.click();a.remove()};" + h[z.end():])

# ---- 3. Dashboard (with map geometry moved out) and Report Studio -------
def frame(name):
    f = one(name + r"\.srcdoc=decode\('([A-Za-z0-9+/=]+)'\)", h)
    return f, base64.b64decode(f.group(1)).decode("utf-8")

f, dash = frame("dash")
g = one(r'<script type="application/json" id="mpdata">(.*?)</script>', dash, re.S)
geo_url = save("mapdata.json", g.group(1))
loader = ("<script>(function(){fetch('" + geo_url + "').then(function(r){if(!r.ok)throw Error(r.status);return r.json()})"
          ".then(function(d){window.__MPD=d;var s=document.createElement('script');s.type='application/json';s.id='mpdata';"
          "s.textContent='{}';document.head.appendChild(s);function go(){if(window.RSLMap)RSLMap.update();else if(window.RSLMap2)RSLMap2.update()}"
          "if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',go);else go()})"
          ".catch(function(e){console.warn('Map data unavailable',e)})})()</script>")
dash = dash[:g.start()] + loader + dash[g.end():]
k = dash.find("<head>") + 6
dash = dash[:k] + guard("parent!==window&&parent.parent.labIdentity") + dash[k:]
dash_url = save("dash.html", dash)
h = h[:f.start()] + "dash.src='" + dash_url + "'" + h[f.end():]

f, studio = frame("studio")
k = studio.find("<head>") + 6
studio = studio[:k] + guard("parent!==window&&parent.parent.labIdentity") + studio[k:]
studio_url = save("studio.html", studio)
h = h[:f.start()] + "studio.src='" + studio_url + "'" + h[f.end():]

# ---- 4. shell -------------------------------------------------------------
k = h.find("<head>") + 6
h = h[:k] + guard("parent!==window&&parent.labIdentity") + h[k:]
app_url = save("app.html", h)

# ---- 5. staff.html loads assets/app.html after sign-in --------------------
sp = os.path.join(root, "staff.html")
s = open(sp, encoding="utf-8").read()
s = re.sub(r'<script type="application/octet-stream" id="bundle">.*?</script>', "", s, flags=re.S)
old_enter = re.search(r"async function enter\(a\)\{\n spin\('Opening the laboratory…'\)\n try\{\n const html=.*?\n\}\n", s, re.S)
new_enter = ("async function enter(a){\n spin('Opening the laboratory…')\n try{await window.openLab(a)}\n"
             " catch{setSess(null);screen('Unable to open the laboratory. Check your connection.');$('gateAct').appendChild(btn('Try again',start,true))}\n}\n"
             "window.openLab=a=>new Promise((ok,fail)=>{\n"
             " window.signedUser=a.id\n"
             " const app=document.createElement('iframe');app.title='Regional Soils Laboratory VII';app.src='assets/" + app_url + "'\n"
             " app.onload=()=>{try{const d=app.contentDocument;if(!d.getElementById('dash')||!d.getElementById('studio'))throw Error();ok()}catch(e){app.remove();gate.hidden=false;fail(e)}}\n"
             " app.onerror=()=>{app.remove();gate.hidden=false;fail(Error())}\n"
             " document.body.append(app);gate.hidden=true\n})\n")
if old_enter:
    s = s[:old_enter.start()] + new_enter + s[old_enter.end():]
else:
    s, n = re.subn(r"app\.src='assets/app\.html\?v=[0-9a-f]+'", "app.src='assets/" + app_url + "'", s)
    if n != 1:
        raise SystemExit("staff.html: enter()/openLab not found")
open(sp, "w", encoding="utf-8", newline="").write(s)
print("%-28s %10d bytes" % ("staff.html", os.path.getsize(sp)))

# ---- 6. phone layout: link assets/mobile.css and refresh the ?v= hashes ---
if os.path.exists(os.path.join(A, "mobile.css")):
    import runpy
    runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "mobile.py"), run_name="mobile")["link"](root)
