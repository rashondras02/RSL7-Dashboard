"""Build the public read-only page from the laboratory shell.

Usage:  python3 -I src/build_public.py assets/app.html index.html
(run src/build_assets.py first). The public page shares assets/dash.html,
assets/xlsx.full.min.js and the zip downloads with staff.html, and never
loads Report Studio.
"""
import re, sys
src, out = sys.argv[1], sys.argv[2]
h = open(src, encoding="utf-8").read()

def rep(old, new, count=1):
    global h
    if old not in h:
        raise SystemExit("missing: " + old[:80])
    h = h.replace(old, new, count)

# 0. the shell lives in assets/; this page lives one level up. Drop the
#    "signed-in only" guard (the public identity below takes its place).
h = re.sub(r"<script>try\{if\(!\(parent!==window&&parent\.labIdentity\)\)throw 0\}catch\(e\)\{location\.replace\(new URL\('\.\./staff\.html',location\.href\)\)\}</script>", "", h, count=1)
for a, b in (('<script src="xlsx.full.min.js?', '<script src="assets/xlsx.full.min.js?'),
             ("dash.src='dash.html?", "dash.src='assets/dash.html?"),
             ("a.href='Classification.zip?", "a.href='assets/Classification.zip?"),
             ("a.href='Cebu-Bohol-Barangays.zip?", "a.href='assets/Cebu-Bohol-Barangays.zip?")):
    rep(a, b)
# phone layout (assets/mobile.css, linked by src/mobile.py)
h = h.replace('href="mobile.css?', 'href="assets/mobile.css?')
if "parent.labIdentity))throw" in h:
    raise SystemExit("guard still present")

# 1. public identity before anything runs
init = ("<script>window.RSL_PUBLIC=true;window.labIdentity={id:'public',role:'public',name:'Public',offline:true};"
        "window.signedUser='public';window.endSession=function(){};window.manageRSL=undefined;</script>")
i = h.find("<head>")
h = h[:i+6] + init + h[i+6:]

# 2. no Report Studio for the public: small stand-in with the hooks the shell calls
m = re.search(r"studio\.src='studio\.html\?v=[0-9a-f]+'", h)
if not m:
    raise SystemExit("missing: studio.src")
stub = ("studio.srcdoc='<!doctype html><div id=out></div><div id=accountTools></div><script>"
        "window.makeDB=function(b){var y=\"2026\";try{b.some(function(t){return t.rows.some(function(r){return r.some(function(c){var m=/^@?(20\\\\d\\\\d)-/.exec(String(c));if(m){y=m[1];return true}})})})}catch(e){}return{_:{recv:y+\"-01-01\"}}};"
        "window.showDB=function(){};window.lookupReportSample=function(){return null};<\\/script>'")
h = h[:m.start()] + stub + h[m.end():]

# 3. header: Sign in instead of Sign out
rep('<button id="leave" onclick="DW().logOff()">Sign out</button>',
    '<a id="site" class="signin" href="website/"><span>RSL-VII </span>website</a><a id="leave" class="signin" href="staff.html">Sign in</a>')

# 4. help dialog wording for the public
h = re.sub(r'<dialog id=info>.*?</dialog>',
    '<dialog id=info><h2>About this dashboard</h2><p>This is the public view of the Regional Soils Laboratory results. '
    'Search a laboratory number or your full name under Status Per Sample, then select the sample to see its results. '
    'Names are hidden.</p><p>For an official certificate of analysis, contact the Regional Soils Laboratory, DA RFO VII. '
    'Laboratory staff can use Sign in.</p><form method=dialog><button class=primary>Close</button></form></dialog>', h, count=1, flags=re.S)

# 5. public-mode styles and dashboard tweaks
pub = r"""
<style>
nav[aria-label="Laboratory pages"],#settings,#studio{display:none!important}
a.signin{display:inline-flex;align-items:center;text-decoration:none;font:bold 13px Arial,sans-serif;color:#fff;border:1px solid #ffffff99;border-radius:9px;padding:8px 14px}
a.signin:hover{background:#ffffff22}
#site{white-space:nowrap}
@media(max-width:700px){#site{font-size:12px;padding:8px;min-height:40px;margin-right:-4px;text-transform:capitalize}#site span{display:none}:root header.hero:has(#site) h1{white-space:normal;overflow:visible;line-height:1.15}}
</style>
<script>
(function(){
var CSS='.who,#expBtn,[data-studio-link],#inst,.idle-toast,#sec-admin,#nav a[href="#sec-admin"]{display:none!important}label.chk:has(#names){display:none!important}';
function tune(){
  var d=dash.contentDocument,w=dash.contentWindow;if(!d||!d.body||!w.RSL){return setTimeout(tune,300)}
  if(!d.getElementById('pubcss')){var s=d.createElement('style');s.id='pubcss';s.textContent=CSS;d.head.appendChild(s)}
  var n=d.getElementById('names');if(n&&!n.checked){n.checked=true;n.dispatchEvent(new w.Event('change'))}
  if(w.RSL.S)w.RSL.S.names=true;
  var q=d.getElementById('q');if(q)q.placeholder='Search your laboratory number or full name, e.g. SCC 1259 or Juan Dela Cruz';
  var sa=d.getElementById('sec-admin');if(sa)sa.remove();
  setTimeout(tune,2000)
}
dash.addEventListener('load',tune);tune();
var st=document.getElementById('state');
new MutationObserver(function(){var t=st.textContent;if(/Sync failed|Sheet unavailable/.test(t)&&!/Updating/.test(t)){}}).observe(st,{childList:true});
})();
</script>
"""
k = h.rfind("</body>")
h = h[:k] + pub + h[k:]

# title and search tags
B="https://rashondras02.github.io/RSL7-Dashboard/"
tags=('<meta name="description" content="Look up your soil test result by laboratory number or name, and see soil pH, nutrient and fertility map summaries from the Regional Soils Laboratory, DA RFO VII.">'
 '<link rel="canonical" href="'+B+'"><meta name="robots" content="index,follow">'
 '<meta property="og:title" content="Regional Soils Laboratory VII · Soil test results"><meta property="og:url" content="'+B+'"><meta property="og:type" content="website">')
h = re.sub(r"<title>[^<]*</title>", lambda m:"<title>Regional Soils Laboratory VII · Soil test results</title>"+tags, h, count=1)
open(out, "w", encoding="utf-8").write(h)
print("ok", len(h))
