"""River levels. Data: USGS Water Services (public domain). Pages embed last values; browser JS refreshes live from USGS."""
import json, os, time, urllib.request
from common import *

STATES = "AL AK AZ AR CA CO CT DE DC FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY".split()
URL = "https://waterservices.usgs.gov/nwis/iv/?format=json&parameterCd=00060&siteType=ST&siteStatus=active&stateCd={s}"

def fetch_state(s):
    for i in range(3):
        try: return json.load(urllib.request.urlopen(URL.format(s=s), timeout=120))
        except Exception: time.sleep(2 + i)
    print("failed", s); return None

def parse(data):
    out = []
    for ts in (data or {}).get("value", {}).get("timeSeries", []):
        vals = ts["values"][0]["value"]
        if not vals: continue
        last = vals[-1]
        try: v = float(last["value"])
        except ValueError: continue
        if v < 0: continue
        out.append({"id": ts["sourceInfo"]["siteCode"][0]["value"], "name": ts["sourceInfo"]["siteName"].title().replace(" Nr ", " near ").replace(" At ", " at "), "cfs": v, "t": last["dateTime"]})
    return out

JS = """<script>fetch('https://waterservices.usgs.gov/nwis/iv/?format=json&parameterCd=00060,00065&sites=%s').then(r=>r.json()).then(d=>{
d.value.timeSeries.forEach(s=>{var v=s.values[0].value.pop();if(!v)return;var c=s.variable.variableCode[0].value;
if(c==='00060')document.getElementById('cfs').textContent=Number(v.value).toLocaleString()+' cfs';
if(c==='00065')document.getElementById('ft').textContent=v.value+' ft';
document.getElementById('upd').textContent='Updated '+new Date(v.dateTime).toLocaleString()})}).catch(()=>{})</script>"""

def build(by_state):
    site = Site("Data: USGS National Water Information System, public domain. Provisional data, subject to revision. Not for safety decisions; check local conditions before entering any river.")
    for st, sites in by_state.items():
        for r in sites:
            s = f"{slug(r['name'])}-{r['id']}"; r["slug"] = s
            site.page(f"/river/{s}/", f"{r['name']}: Current Water Level and Flow",
                      f"Current streamflow for {r['name']} ({st}): about {r['cfs']:,.0f} cubic feet per second. Live USGS gauge data.",
                      f"<h1>{escape(r['name'])}</h1><p class=lede>USGS gauge {r['id']}, {st}</p><div class=stats><div><b id=cfs>{r['cfs']:,.0f} cfs</b><span>streamflow</span></div>"
                      f"<div><b id=ft>–</b><span>gauge height</span></div></div><p id=upd class=lede>Last build reading: {escape(r['t'])}</p>")
            # live refresh script goes in body
            p = OUT / "river" / s / "index.html"; p.write_text(p.read_text().replace("</main>", JS % r["id"] + "</main>"), encoding="utf-8")
        site.page(f"/state/{st.lower()}/", f"River Levels and Streamflow in {st}", f"Live water levels for {len(sites)} river gauges in {st}.",
                  f"<h1>River levels in {st}</h1><ul class=grid>" + "".join(f'<li><a href="/river/{r["slug"]}/">{escape(r["name"])}</a></li>' for r in sorted(sites, key=lambda r: r["name"])) + "</ul>")
    site.page("/", f"{SITE_NAME}: River Levels", "Current river levels and streamflow from USGS gauges.",
              "<h1>River levels</h1><p class=lede>Pick a state.</p><ul class=grid>" + "".join(f'<li><a href="/state/{s.lower()}/">{s}</a> ({len(l)})</li>' for s, l in sorted(by_state.items())) + "</ul>")
    site.finish()

if __name__ == "__main__":
    by = {s: parse(fetch_state(s)) for s in STATES}
    build({s: l for s, l in by.items() if l})
