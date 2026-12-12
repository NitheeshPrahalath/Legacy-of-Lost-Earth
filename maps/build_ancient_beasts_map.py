#!/usr/bin/env python3
"""Build a Leaflet map, CSV, and KML for the 27 Ancient Beast arrival zones."""
import csv
import html
import json
import math
from pathlib import Path

OUT = Path(__file__).resolve().parent

# name, lat, lon, star, survival rate, 100-120km population, raw survivors, final survivors, notes
DEFAULT_BEASTS = [
    ("Great Jade Turtle", 36.2565, 117.1010, 53.0, "0.05%*", 13000000, 6500, 6500, "Mount Tai, China. Dense North China Plain settlements; 52.5-54 star cap applies."),
    ("Mountain-God Titan", 49.8075, 86.59, 57.0, "0.03%", 20000, 6, 0, "Belukha Mountain, Altai (Russia-Kazakhstan border region). Remote Siberian/Altai highlands; below 40 threshold."),
    ("Ragnarok Gorgon", 40.0859, 22.3583, 54.0, "0.05%*", 1100000, 550, 550, "Mount Olympus, Greece. Northern Greece settlements; 52.5-54 star cap applies."),
    ("Divine Pegasus", 46.5368, 7.9625, 58.0, "0.02%", 2500000, 500, 500, "Jungfrau Peak, Switzerland. Alpine valleys; now the only Alpine arrival zone after Seraph and Griffin were relocated."),
    ("Leviathan of Black Depths", -4.8769, 29.6267, 57.5, "0.025%", 1500000, 375, 375, "Kigoma shoreline, Lake Tanganyika, Tanzania."),
    ("Volcanic Kraken", -6.1021, 105.4234, 59.0, "0.01%", 2800000, 280, 280, "Krakatau, Indonesia. Coastal Lampung/Banten exposure depending on radius."),
    ("Skyward Storm Behemoth", -32.6532, -70.0109, 58.0, "0.02%", 1300000, 260, 260, "Aconcagua, Argentina. Includes Mendoza-side settlements."),
    ("Thunderclaw Griffin", -43.5950, 170.1413, 58.5, "0.015%", 8000, 1.2, 0, "Aoraki / Mount Cook, New Zealand. Remote Mackenzie Basin; no settlement cluster within radius. Below 40 threshold."),
    ("Ouroboros Serpent", 29.9792, 31.1342, 59.0, "0.01%", 20000000, 2000, 2000, "Giza / Nile, Egypt. Greater Cairo exposure; historic Nile corridor."),
    ("Infernal Phoenix", 33.6675, 135.8830, 55.5, "0.045%", 250000, 112.5, 113, "Nachi Waterfall, Japan. Kii Peninsula coastal settlements; Nachikatsuura local population ~13k."),
    ("Blood Moon Wolf", 43.7417, -110.8028, 56.5, "0.035%", 200000, 70, 70, "Grand Teton, USA. Jackson Hole / regional Wyoming-Idaho settlements."),
    ("Golden Lioness", -2.4333, 34.8333, 57.0, "0.03%", 200000, 60, 60, "Seronera Valley, Serengeti, Tanzania. Sparse regional settlements."),
    ("Abyssal Tiamat", 37.5, -32.0, 60.0, "0.001%", 250000, 2.5, 0, "Mid-Atlantic Ridge near the Azores (approximate reference point). Below 40 threshold."),
    ("Thunder Seraph", 43.3499, 42.4453, 60.0, "0.001%", 1200000, 12, 0, "Mount Elbrus, Russia. Kabardino-Balkaria / Caucasian Mineral Waters exposure; 60★ storm extends beyond 120 km. Below threshold regardless."),
    ("Typhoon Leviathan", 53.56, 108.17, 55.0, "0.05%", 25000, 12.5, 0, "Lake Baikal (central basin), Russia. Sparse Buryatia shoreline settlements; below 40 threshold."),
    ("Abyssal Hydra", 36.4000, 25.3960, 59.5, "0.0055%", 50000, 2.75, 0, "Santorini Caldera, Greece. Below 40 threshold."),
    ("Emerald Basilisk", -2.0, -62.5, 55.5, "0.045%", 50000, 22.5, 0, "Jau National Park, Brazil. Below 40 threshold."),
    ("Fire Ape King", 15.335, 76.46, 56.0, "0.04%", 4000000, 1600, 1600, "Hampi, Karnataka, India. Historic Vijayanagara site (Kishkindha/Hanuman tradition); Ballari-Hospet region exposure."),
    ("Frostbeard Yeti", 53.1106, -119.1561, 56.0, "0.04%", 10000, 4, 0, "Mount Robson, Canada. Below 40 threshold."),
    ("Skyfire Dragon", 31.0672, 81.3119, 60.0, "0.001%", 10000, 0.1, 0, "Mount Kailash, Tibet. Below 40 threshold."),
    ("Celestial Wyvern", 63.0692, -151.0070, 52.5, "0.05%*", 5000, 2.5, 0, "Denali, Alaska, USA. Below 40 threshold; 52.5-54 star cap applies."),
    ("Mountain Mauler", 19.7936, 18.5512, 55.0, "0.05%", 5000, 2.5, 0, "Emi Koussi Volcano, Chad. Below 40 threshold."),
    ("Radiant Phoenix", -14.6667, 145.4500, 57.0, "0.03%", 3000, 0.9, 0, "Lizard Island, Australia. Below 40 threshold."),
    ("Primal Roc", 68.9186, -29.8986, 60.0, "0.001%", 0, 0, 0, "Gunnbjorn Fjeld, Greenland (Denmark). Remote ice-sheet peak; no permanent residents."),
    ("Moonshadow Leviathan", -81.5, 175.0, 58.0, "0.02%", 0, 0, 0, "Ross Ice Shelf, Antarctica. No permanent residents."),
    ("Eclipsing Behemoth", -80.3667, 77.35, 60.0, "0.001%", 0, 0, 0, "Dome A (Argus Dome), East Antarctica. No permanent residents."),
    ("Celestial Kraken", 11.3733, 142.5917, 59.5, "0.0055%", 0, 0, 0, "Challenger Deep, Mariana Trench. Open ocean."),
]

def tier(star):
    if star <= 54.0:
        return ("52.5-54.0", "#2c7bb6")
    if star <= 56.5:
        return ("54.5-56.5", "#00a6a6")
    if star <= 58.5:
        return ("57.0-58.5", "#fdae61")
    if star <= 59.5:
        return ("59.0-59.5", "#d7191c")
    return ("60.0", "#7b3294")

def destination(lat, lon, bearing, distance_km):
    radius = 6371.0088
    d = distance_km / radius
    lat1 = math.radians(lat)
    lon1 = math.radians(lon)
    br = math.radians(bearing)
    lat2 = math.asin(math.sin(lat1) * math.cos(d) + math.cos(lat1) * math.sin(d) * math.cos(br))
    lon2 = lon1 + math.atan2(math.sin(br) * math.sin(d) * math.cos(lat1),
                             math.cos(d) - math.sin(lat1) * math.sin(lat2))
    return math.degrees(lat2), (math.degrees(lon2) + 540) % 360 - 180

def circle(lat, lon, radius_km, steps=96):
    pts = [destination(lat, lon, i * 360.0 / steps, radius_km) for i in range(steps)]
    pts.append(pts[0])
    return pts

def kml_color(hex_color, alpha="55"):
    h = hex_color.lstrip("#")
    r, g, b = h[0:2], h[2:4], h[4:6]
    return f"{alpha}{b}{g}{r}".lower()

# CSV is the editable source of truth. Create it from defaults on first run.
csv_path = OUT / "ancient_beasts_map.csv"
if not csv_path.exists():
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["name", "lat", "lon", "star", "survival_rate", "population_100_120km", "raw_survivors", "final_survivors", "notes"])
        for b in DEFAULT_BEASTS:
            w.writerow(b)

BEASTS = []
with csv_path.open(newline="", encoding="utf-8") as f:
    for row in csv.DictReader(f):
        BEASTS.append((
            row["name"],
            float(row["lat"]),
            float(row["lon"]),
            float(row["star"]),
            row["survival_rate"],
            int(float(row["population_100_120km"])),
            float(row["raw_survivors"]),
            int(float(row["final_survivors"])),
            row["notes"],
        ))

# HTML
data = []
for name, lat, lon, star, rate, pop, raw, final, notes in BEASTS:
    label, color = tier(star)
    data.append({
        "name": name, "lat": lat, "lon": lon, "star": star,
        "rate": rate, "pop": pop, "raw": raw, "final": final,
        "notes": notes, "tier": label, "color": color,
    })

html_doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Ancient Beasts — Arrival Zones (100–120 km)</title>
<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
<style>
  html, body, #map {{ height: 100%; margin: 0; background: #0b1020; }}
  .info-box {{
    background: rgba(12, 18, 34, 0.94); color: #e8eefc; padding: 12px 14px;
    border-radius: 10px; box-shadow: 0 8px 24px rgba(0,0,0,.35); max-width: 340px;
    font: 13px/1.45 system-ui, -apple-system, Segoe UI, sans-serif;
  }}
  .info-box h1 {{ font-size: 15px; margin: 0 0 6px; }}
  .info-box p {{ margin: 4px 0; color: #c7d2e8; }}
  .info-box .warn {{ color: #ffd166; }}
  .legend {{
    background: rgba(12, 18, 34, 0.94); color: #e8eefc; padding: 10px 12px;
    border-radius: 10px; box-shadow: 0 8px 24px rgba(0,0,0,.35);
    font: 12px/1.5 system-ui, -apple-system, Segoe UI, sans-serif;
  }}
  .legend h3 {{ font-size: 12px; margin: 0 0 6px; text-transform: uppercase; letter-spacing: .06em; color:#9fb0d0; }}
  .swatch {{ display:inline-block; width: 12px; height: 12px; border-radius: 50%; margin-right: 7px; vertical-align: -1px; }}
  .beast-label {{
    background: rgba(12,18,34,.88); color:#e8eefc; border:1px solid rgba(255,255,255,.18);
    border-radius: 4px; padding: 1px 5px; font: 11px/1.2 system-ui, sans-serif;
    white-space: nowrap; box-shadow: 0 2px 8px rgba(0,0,0,.35);
  }}
  .leaflet-popup-content {{ font: 13px/1.45 system-ui, -apple-system, Segoe UI, sans-serif; }}
  .leaflet-popup-content table {{ border-collapse: collapse; }}
  .leaflet-popup-content td {{ padding: 2px 6px 2px 0; vertical-align: top; }}
  .leaflet-popup-content td:first-child {{ color:#555; white-space: nowrap; }}
  .leaflet-control-layers {{ font: 12px/1.4 system-ui, sans-serif; }}
</style>
</head>
<body>
<div id="map"></div>
<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
<script>
const BEASTS = {json.dumps(data, ensure_ascii=False)};

const map = L.map('map', {{ worldCopyJump: true, minZoom: 2 }}).setView([20, 0], 2);

L.tileLayer('https://{{s}}.tile.openstreetmap.org/{{z}}/{{x}}/{{y}}.png', {{
  maxZoom: 19,
  attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
}}).addTo(map);

function destination(lat, lon, bearing, distanceKm) {{
  const R = 6371.0088;
  const d = distanceKm / R;
  const lat1 = lat * Math.PI / 180;
  const lon1 = lon * Math.PI / 180;
  const br = bearing * Math.PI / 180;
  const lat2 = Math.asin(Math.sin(lat1) * Math.cos(d) + Math.cos(lat1) * Math.sin(d) * Math.cos(br));
  const lon2 = lon1 + Math.atan2(Math.sin(br) * Math.sin(d) * Math.cos(lat1),
                                 Math.cos(d) - Math.sin(lat1) * Math.sin(lat2));
  return [lat2 * 180 / Math.PI, ((lon2 * 180 / Math.PI) + 540) % 360 - 180];
}}

function geodesicCircle(lat, lon, radiusKm, steps = 96) {{
  const pts = [];
  for (let i = 0; i < steps; i++) pts.push(destination(lat, lon, i * 360 / steps, radiusKm));
  pts.push(pts[0]);
  return pts;
}}

function fmt(n) {{ return Number(n).toLocaleString(); }}
function pct(n) {{ return Number(n).toLocaleString(undefined, {{ maximumFractionDigits: 3 }}); }}

const zones120 = L.layerGroup();
const zones100 = L.layerGroup();
const markers = L.layerGroup();
const labels = L.layerGroup();

BEASTS.forEach(b => {{
  const outer = geodesicCircle(b.lat, b.lon, 120);
  const inner = geodesicCircle(b.lat, b.lon, 100);

  const popup = `
    <strong>${{b.name}}</strong><br>
    <em>${{b.star}}★ · ${{b.tier}} tier</em>
    <table>
      <tr><td>Survival rate</td><td>${{b.rate}}</td></tr>
      <tr><td>Population (100–120 km)</td><td>${{fmt(b.pop)}}</td></tr>
      <tr><td>Raw survivors</td><td>${{pct(b.raw)}}</td></tr>
      <tr><td>Final survivors</td><td><strong>${{fmt(b.final)}}</strong></td></tr>
      <tr><td>Radius</td><td>100 km inner / 120 km max</td></tr>
    </table>
    <p style="margin:6px 0 0;color:#555">${{b.notes}}</p>`;

  L.polygon(outer, {{
    color: b.color, weight: 1, opacity: 0.65, dashArray: '4 5',
    fillColor: b.color, fillOpacity: 0.035
  }}).bindPopup(popup).addTo(zones120);

  L.polygon(inner, {{
    color: b.color, weight: 1.4, opacity: 0.85,
    fillColor: b.color, fillOpacity: 0.10
  }}).bindPopup(popup).addTo(zones100);

  L.circleMarker([b.lat, b.lon], {{
    radius: 5.5, color: '#0b1020', weight: 1.5,
    fillColor: b.color, fillOpacity: 1
  }}).bindPopup(popup).bindTooltip(`${{b.name}} — ${{b.star}}★`, {{ sticky: true }}).addTo(markers);

  L.marker([b.lat, b.lon], {{
    interactive: false,
    icon: L.divIcon({{
      className: '',
      html: `<div class="beast-label">${{b.name}}</div>`,
      iconSize: [0, 0],
      iconAnchor: [-8, 8]
    }})
  }}).addTo(labels);
}});

zones120.addTo(map);
zones100.addTo(map);
markers.addTo(map);

L.control.layers(null, {{
  '120 km max zones': zones120,
  '100 km inner zones': zones100,
  'Beast markers': markers,
  'Beast labels': labels
}}, {{ collapsed: false }}).addTo(map);

const info = L.control({{ position: 'topleft' }});
info.onAdd = function () {{
  const div = L.DomUtil.create('div', 'info-box');
  div.innerHTML = `
    <h1>Ancient Beasts — Arrival Zones</h1>
    <p><strong>27 arrival zones only.</strong> Not a global survivor count.</p>
    <p>Inner filled ring = <strong>100 km</strong>; dashed outer ring = <strong>120 km max check</strong>.</p>
    <p class="warn">Overlapping zones are not de-duplicated. Alps: only Jungfrau remains.</p>`;
  return div;
}};
info.addTo(map);

const legend = L.control({{ position: 'bottomright' }});
legend.onAdd = function () {{
  const div = L.DomUtil.create('div', 'legend');
  const tiers = [
    ['52.5–54.0★', '#2c7bb6'],
    ['54.5–56.5★', '#00a6a6'],
    ['57.0–58.5★', '#fdae61'],
    ['59.0–59.5★', '#d7191c'],
    ['60.0★', '#7b3294']
  ];
  div.innerHTML = '<h3>Star tier</h3>' + tiers.map(t =>
    `<div><span class="swatch" style="background:${{t[1]}}"></span>${{t[0]}}</div>`
  ).join('') + '<div style="margin-top:6px;color:#9fb0d0">Click a zone or marker for data.</div>';
  return div;
}};
legend.addTo(map);

const pts = BEASTS.map(b => [b.lat, b.lon]);
map.fitBounds(L.latLngBounds(pts).pad(0.18));
</script>
</body>
</html>
"""
(OUT / "ancient_beasts_map.html").write_text(html_doc, encoding="utf-8")

# KML
kml_parts = ['<?xml version="1.0" encoding="UTF-8"?>',
             '<kml xmlns="http://www.opengis.net/kml/2.2">',
             '<Document>',
             '<name>Ancient Beasts — Arrival Zones (100–120 km)</name>',
             '<description>27 arrival zones only; not a global survivor count. 100 km inner ring, 120 km maximum check radius.</description>']

for label, color in [("52.5-54.0", "#2c7bb6"), ("54.5-56.5", "#00a6a6"),
                     ("57.0-58.5", "#fdae61"), ("59.0-59.5", "#d7191c"), ("60.0", "#7b3294")]:
    style_id = "tier_" + label.replace(".", "_").replace("-", "_")
    kml_parts += [f'<Style id="{style_id}">',
                  f'<LineStyle><color>{kml_color(color, "ff")}</color><width>1.2</width></LineStyle>',
                  f'<PolyStyle><color>{kml_color(color, "22")}</color></PolyStyle>',
                  '</Style>']

kml_parts.append('<Folder><name>120 km max zones</name>')
for name, lat, lon, star, rate, pop, raw, final, notes in BEASTS:
    label, color = tier(star)
    style_id = "tier_" + label.replace(".", "_").replace("-", "_")
    coords = " ".join(f"{lo:.6f},{la:.6f},0" for la, lo in circle(lat, lon, 120))
    desc = html.escape(f"{star} star; survival {rate}; population (100-120 km) {pop:,}; raw survivors {raw}; final survivors {final:,}. {notes}")
    kml_parts += [f'<Placemark><name>{html.escape(name)} — 120 km</name>',
                  f'<description>{desc}</description>',
                  f'<styleUrl>#{style_id}</styleUrl>',
                  f'<Polygon><outerBoundaryIs><LinearRing><coordinates>{coords}</coordinates></LinearRing></outerBoundaryIs></Polygon>',
                  '</Placemark>']
kml_parts.append('</Folder>')

kml_parts.append('<Folder><name>100 km inner zones</name>')
for name, lat, lon, star, rate, pop, raw, final, notes in BEASTS:
    label, color = tier(star)
    style_id = "tier_" + label.replace(".", "_").replace("-", "_")
    coords = " ".join(f"{lo:.6f},{la:.6f},0" for la, lo in circle(lat, lon, 100))
    desc = html.escape(f"{star} star; survival {rate}; population (100-120 km) {pop:,}; raw survivors {raw}; final survivors {final:,}. {notes}")
    kml_parts += [f'<Placemark><name>{html.escape(name)} — 100 km</name>',
                  f'<description>{desc}</description>',
                  f'<styleUrl>#{style_id}</styleUrl>',
                  f'<Polygon><outerBoundaryIs><LinearRing><coordinates>{coords}</coordinates></LinearRing></outerBoundaryIs></Polygon>',
                  '</Placemark>']
kml_parts.append('</Folder>')

kml_parts.append('<Folder><name>Beast points</name>')
for name, lat, lon, star, rate, pop, raw, final, notes in BEASTS:
    label, color = tier(star)
    style_id = "tier_" + label.replace(".", "_").replace("-", "_")
    desc = html.escape(f"{star} star; survival {rate}; population (100-120 km) {pop:,}; raw survivors {raw}; final survivors {final:,}. {notes}")
    kml_parts += [f'<Placemark><name>{html.escape(name)}</name>',
                  f'<description>{desc}</description>',
                  f'<styleUrl>#{style_id}</styleUrl>',
                  f'<Point><coordinates>{lon:.6f},{lat:.6f},0</coordinates></Point>',
                  '</Placemark>']
kml_parts.append('</Folder>')

kml_parts += ['</Document>', '</kml>']
(OUT / "ancient_beasts.kml").write_text("\n".join(kml_parts), encoding="utf-8")

print(f"Wrote {csv_path}")
print(f"Wrote {OUT / 'ancient_beasts_map.html'}")
print(f"Wrote {OUT / 'ancient_beasts.kml'}")
print(f"Beasts: {len(BEASTS)}")
print(f"Initial population: {sum(b[5] for b in BEASTS):,}")
print(f"Raw survivors: {sum(b[6] for b in BEASTS):,.2f}")
print(f"Final survivors: {sum(b[7] for b in BEASTS):,}")
