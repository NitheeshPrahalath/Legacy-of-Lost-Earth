#!/usr/bin/env python3
"""Build one Leaflet map for SDD military bases + Ancient Beast arrival zones."""
import csv
import html
import json
import math
from pathlib import Path

OUT = Path(__file__).resolve().parent

BRANCH_COLORS = {
    "TPV": "#4b7f52",
    "HRA": "#2b7fb8",
    "ASC": "#7fb6ff",
    "OSL": "#8e7cc3",
    "VG": "#111111",
    "Logistics": "#b07d2b",
}
KIND_STYLE = {
    "supreme": ("Supreme Command", "#d7191c"),
    "branch_hq": ("Branch HQ", "#fdae61"),
    "regional_command": ("Regional Command", "#ffd166"),
    "joint_base": ("Joint Base", "#4daf4a"),
    "fleet_maelstrom": ("HRA Maelstrom (Class II)", "#00c2ff"),
    "fleet_abyss": ("HRA Abyss (Class I)", "#7b3294"),
}
ANCIENT_TIERS = [
    ("52.5-54.0", "#2c7bb6"),
    ("54.5-56.5", "#00a6a6"),
    ("57.0-58.5", "#fdae61"),
    ("59.0-59.5", "#d7191c"),
    ("60.0", "#7b3294"),
]


def split_branches(s):
    return [p.strip() for p in str(s or "").replace(",", ";").split(";") if p.strip()]


def color_for_branches(branches):
    parts = split_branches(branches)
    if not parts:
        return "#999999"
    if len(parts) == 1:
        return BRANCH_COLORS.get(parts[0], "#999999")
    return "#e4572e"


def ancient_tier(star):
    if star <= 54.0:
        return ANCIENT_TIERS[0]
    if star <= 56.5:
        return ANCIENT_TIERS[1]
    if star <= 58.5:
        return ANCIENT_TIERS[2]
    if star <= 59.5:
        return ANCIENT_TIERS[3]
    return ANCIENT_TIERS[4]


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


def read_csv(path):
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


bases = read_csv(OUT / "military_bases_map.csv")
fleet = read_csv(OUT / "military_fleet_map.csv")
beasts = read_csv(OUT / "ancient_beasts_map.csv")

for r in bases + fleet:
    r["lat"] = float(r["lat"])
    r["lon"] = float(r["lon"])
    r["branch_list"] = split_branches(r.get("branches", ""))
    r["branch_color"] = color_for_branches(r.get("branches", ""))
    r["kind_label"], r["kind_color"] = KIND_STYLE.get(r["kind"], (r["kind"], "#888888"))

for r in beasts:
    r["lat"] = float(r["lat"])
    r["lon"] = float(r["lon"])
    r["star"] = float(r["star"])
    r["population_100_120km"] = int(float(r["population_100_120km"]))
    r["raw_survivors"] = float(r["raw_survivors"])
    r["final_survivors"] = int(float(r["final_survivors"]))
    r["tier"], r["color"] = ancient_tier(r["star"])

data = {
    "bases": bases,
    "fleet": fleet,
    "beasts": beasts,
    "branchColors": BRANCH_COLORS,
    "ancientTiers": ANCIENT_TIERS,
}

HTML = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>SDD Bases & HRA Fleet + Ancient Beast Zones</title>
<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
<style>
  html, body, #map { height: 100%; margin: 0; background: #0b1020; }
  .map-panel {
    background: rgba(12, 18, 34, 0.95); color: #e8eefc;
    border-radius: 10px; box-shadow: 0 8px 24px rgba(0,0,0,.38);
    font: 12px/1.45 system-ui, -apple-system, Segoe UI, sans-serif;
  }
  .info-box { max-width: 380px; overflow: hidden; }
  .info-head {
    display: flex; align-items: center; justify-content: space-between; gap: 10px;
    padding: 10px 12px; cursor: pointer; user-select: none;
  }
  .info-head strong { font-size: 13px; }
  .info-head button {
    border: 1px solid rgba(255,255,255,.25); background: rgba(255,255,255,.08);
    color: #e8eefc; border-radius: 6px; width: 26px; height: 24px; cursor: pointer;
    font-size: 15px; line-height: 1;
  }
  .info-body { padding: 0 12px 12px; color: #c7d2e8; }
  .info-box.collapsed .info-body { display: none; }
  .info-body p { margin: 4px 0 8px; }
  .info-body .warn { color: #ffd166; }
  .legend-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 4px 10px; margin-top: 8px; }
  .legend-grid div { white-space: nowrap; }
  .swatch {
    display: inline-block; width: 11px; height: 11px; border-radius: 3px;
    margin-right: 6px; vertical-align: -1px; border: 1px solid rgba(255,255,255,.25);
  }
  .dot {
    display: inline-block; width: 9px; height: 9px; border-radius: 50%;
    margin-right: 6px; vertical-align: 0; border: 1px solid rgba(255,255,255,.35);
  }
  .layers-panel { width: 250px; max-height: calc(100vh - 36px); overflow: auto; }
  .layers-panel .panel-head { padding: 10px 12px 4px; font-weight: 700; font-size: 13px; }
  .layers-panel .panel-actions { padding: 4px 12px 8px; display: flex; gap: 6px; flex-wrap: wrap; }
  .layers-panel .panel-actions button {
    border: 1px solid rgba(255,255,255,.18); background: rgba(255,255,255,.07);
    color: #dfe8fa; border-radius: 6px; padding: 3px 8px; cursor: pointer; font-size: 11px;
  }
  .layers-panel .panel-actions button:hover { background: rgba(255,255,255,.14); }
  .layer-group { border-top: 1px solid rgba(255,255,255,.10); padding: 7px 12px 9px; }
  .layer-group-title { color: #9fb0d0; text-transform: uppercase; letter-spacing: .06em; font-size: 10px; margin-bottom: 5px; }
  .layer-row { display: flex; align-items: center; gap: 7px; padding: 2px 0; color: #dfe8fa; }
  .layer-row input { accent-color: #5aa9ff; }
  .layer-row label { cursor: pointer; }
  .label {
    background: rgba(12,18,34,.88); color:#e8eefc; border:1px solid rgba(255,255,255,.18);
    border-radius: 4px; padding: 1px 5px; font: 10px/1.2 system-ui, sans-serif;
    white-space: nowrap; box-shadow: 0 2px 8px rgba(0,0,0,.35);
  }
  .leaflet-popup-content { font: 13px/1.45 system-ui, -apple-system, Segoe UI, sans-serif; min-width: 220px; }
  .leaflet-popup-content table { border-collapse: collapse; width:100%; }
  .leaflet-popup-content td { padding: 2px 6px 2px 0; vertical-align: top; }
  .leaflet-popup-content td:first-child { color:#555; white-space: nowrap; width: 92px; }
  .badges { margin-top: 4px; }
  .badge { display:inline-block; padding:1px 6px; margin:0 4px 4px 0; border-radius: 999px; color:#fff; font-size:11px; font-weight:600; }
</style>
</head>
<body>
<div id="map"></div>
<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
<script>
const DATA = __DATA__;
const BRANCH_COLORS = DATA.branchColors;
const ANCIENT_TIERS = DATA.ancientTiers;
const BASES = DATA.bases;
const FLEET = DATA.fleet;
const BEASTS = DATA.beasts;

const map = L.map('map', { worldCopyJump: true, minZoom: 2 }).setView([30, 135], 4);

L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
  maxZoom: 19,
  attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
}).addTo(map);

function destination(lat, lon, bearing, distanceKm) {
  const R = 6371.0088;
  const d = distanceKm / R;
  const lat1 = lat * Math.PI / 180;
  const lon1 = lon * Math.PI / 180;
  const br = bearing * Math.PI / 180;
  const lat2 = Math.asin(Math.sin(lat1) * Math.cos(d) + Math.cos(lat1) * Math.sin(d) * Math.cos(br));
  const lon2 = lon1 + Math.atan2(Math.sin(br) * Math.sin(d) * Math.cos(lat1), Math.cos(d) - Math.sin(lat1) * Math.sin(lat2));
  return [lat2 * 180 / Math.PI, ((lon2 * 180 / Math.PI) + 540) % 360 - 180];
}
function circle(lat, lon, radiusKm, steps = 96) {
  const pts = [];
  for (let i = 0; i < steps; i++) pts.push(destination(lat, lon, i * 360 / steps, radiusKm));
  pts.push(pts[0]);
  return pts;
}
function esc(s) { return String(s ?? '').replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c])); }
function fmt(n) { return Number(n).toLocaleString(); }
function pct(n) { return Number(n).toLocaleString(undefined, { maximumFractionDigits: 3 }); }
function badges(list) {
  if (!list || !list.length) return '';
  return '<div class="badges">' + list.map(b => `<span class="badge" style="background:${BRANCH_COLORS[b] || '#666'}">${esc(b)}</span>`).join('') + '</div>';
}

const layers = {
  ancient120: L.layerGroup(),
  ancient100: L.layerGroup(),
  ancientMarkers: L.layerGroup(),
  ancientLabels: L.layerGroup(),
  milSupreme: L.layerGroup(),
  milBranch: L.layerGroup(),
  milRegional: L.layerGroup(),
  milBases: L.layerGroup(),
  milMaelstrom: L.layerGroup(),
  milAbyss: L.layerGroup(),
  milLabels: L.layerGroup(),
};

const baseMarkers = {};
const baseLabels = {};
const baseBranches = {};
BASES.forEach(r => { baseBranches[r.id] = r.branch_list || []; });

function militaryPopup(r, extra = '') {
  return `<strong>${esc(r.name)}</strong><br><em>${esc(r.id)} · ${esc(r.kind_label)}</em>
    ${badges(r.branch_list)}
    <table>
      <tr><td>Region</td><td>${esc(r.region || '-')}</td></tr>
      <tr><td>Prefecture</td><td>${esc(r.prefecture || '-')}</td></tr>
      <tr><td>Location</td><td>${esc(r.location || '-')}</td></tr>
      <tr><td>Branches</td><td>${esc((r.branch_list || []).join(', ') || '-')}</td></tr>
      ${extra}
    </table>
    <p style="margin:6px 0 0;color:#555">${esc(r.notes || '')}</p>`;
}

function ancientPopup(b, extra = '') {
  return `<strong>${esc(b.name)}</strong><br><em>${b.star}★ · ${esc(b.tier)} tier</em>
    <table>
      <tr><td>Survival rate</td><td>${esc(b.survival_rate)}</td></tr>
      <tr><td>Population (100–120 km)</td><td>${fmt(b.population_100_120km)}</td></tr>
      <tr><td>Raw survivors</td><td>${pct(b.raw_survivors)}</td></tr>
      <tr><td>Final survivors</td><td><strong>${fmt(b.final_survivors)}</strong></td></tr>
      ${extra}
    </table>
    <p style="margin:6px 0 0;color:#555">${esc(b.notes)}</p>`;
}

BEASTS.forEach(b => {
  const outer = circle(b.lat, b.lon, 120);
  const inner = circle(b.lat, b.lon, 100);

  L.polygon(outer, {
    color: b.color, weight: 1, opacity: 0.65,
    fillColor: b.color, fillOpacity: 0.035
  }).bindPopup(ancientPopup(b)).addTo(layers.ancient120);

  L.polygon(inner, {
    color: b.color, weight: 1.4, opacity: 0.85,
    fillColor: b.color, fillOpacity: 0.10
  }).bindPopup(ancientPopup(b)).addTo(layers.ancient100);

  L.circleMarker([b.lat, b.lon], {
    radius: 5.5, color: '#0b1020', weight: 1.5, fillColor: b.color, fillOpacity: 1
  }).bindPopup(ancientPopup(b)).bindTooltip(`${b.name} — ${b.star}★`, { sticky: true }).addTo(layers.ancientMarkers);

  L.marker([b.lat, b.lon], {
    interactive: false,
    icon: L.divIcon({ className: '', html: `<div class="label">${esc(b.name)}</div>`, iconSize: [0, 0], iconAnchor: [-8, 8] })
  }).addTo(layers.ancientLabels);
});

function addBase(r) {
  const radius = r.kind === 'supreme' ? 10 : (r.kind === 'regional_command' ? 8 : (r.kind === 'branch_hq' ? 8 : 6));
  const color = r.kind === 'joint_base' ? r.branch_color : r.kind_color;
  const marker = L.circleMarker([r.lat, r.lon], {
    radius, color: '#0b1020', weight: 1.5, fillColor: color, fillOpacity: 0.95
  }).bindPopup(militaryPopup(r));
  marker.bindTooltip(`${r.id}: ${r.name}`, { sticky: true });
  const target = r.kind === 'supreme' ? layers.milSupreme : r.kind === 'branch_hq' ? layers.milBranch : r.kind === 'regional_command' ? layers.milRegional : layers.milBases;
  marker.addTo(target);
  if (r.kind === 'joint_base') baseMarkers[r.id] = marker;

  const label = L.marker([r.lat, r.lon], {
    interactive: false,
    icon: L.divIcon({ className: '', html: `<div class="label">${esc(r.id)}</div>`, iconSize: [0, 0], iconAnchor: [-8, 8] })
  }).addTo(layers.milLabels);
  if (r.kind === 'joint_base') baseLabels[r.id] = label;
}

function addFleet(r) {
  const isAbyss = r.kind === 'fleet_abyss';
  const color = isAbyss ? '#7b3294' : '#00c2ff';
  const radiusKm = isAbyss ? 250 : 120;
  const ring = L.polygon(circle(r.lat, r.lon, radiusKm), {
    color, weight: isAbyss ? 2 : 1.4, opacity: 0.85,
    dashArray: isAbyss ? '6 6' : '4 5',
    fillColor: color, fillOpacity: isAbyss ? 0.06 : 0.08
  }).bindPopup(militaryPopup(r, `<tr><td>Patrol radius</td><td>${radiusKm} km (approx.)</td></tr>`));
  ring.addTo(isAbyss ? layers.milAbyss : layers.milMaelstrom);

  L.marker([r.lat, r.lon], {
    icon: L.divIcon({ className: '', html: `<div style="font:700 11px/1 system-ui,sans-serif;color:${color};text-shadow:0 1px 4px #000,0 0 10px #000;">${isAbyss ? '⬢ ABYSS' : '▲ MAELSTROM'}</div>`, iconSize: [0, 0], iconAnchor: [18, 6] })
  }).bindPopup(militaryPopup(r, `<tr><td>Patrol radius</td><td>${radiusKm} km (approx.)</td></tr>`)).addTo(isAbyss ? layers.milAbyss : layers.milMaelstrom);

  L.circleMarker([r.lat, r.lon], { radius: isAbyss ? 8 : 6, color: '#071018', weight: 1.5, fillColor: color, fillOpacity: 1 })
    .bindPopup(militaryPopup(r, `<tr><td>Patrol radius</td><td>${radiusKm} km (approx.)</td></tr>`))
    .addTo(isAbyss ? layers.milAbyss : layers.milMaelstrom);
}

BASES.forEach(addBase);
FLEET.forEach(addFleet);

Object.values(layers).forEach(l => l.addTo(map));
map.removeLayer(layers.ancientLabels);
map.removeLayer(layers.milLabels);

function selectedBranches() {
  return new Set([...document.querySelectorAll('input[data-branch]:checked')].map(i => i.dataset.branch));
}

function applyBranchFilter() {
  const selected = selectedBranches();
  Object.entries(baseMarkers).forEach(([id, marker]) => {
    const branches = baseBranches[id] || [];
    const match = selected.size === 0 || branches.some(b => selected.has(b));
    if (match) {
      if (!layers.milBases.hasLayer(marker)) layers.milBases.addLayer(marker);
      if (baseLabels[id] && !layers.milLabels.hasLayer(baseLabels[id])) layers.milLabels.addLayer(baseLabels[id]);
    } else {
      layers.milBases.removeLayer(marker);
      if (baseLabels[id]) layers.milLabels.removeLayer(baseLabels[id]);
    }
  });
}

const layerDefs = [
  { section: 'Ancient Beasts', key: 'ancient120', label: '120 km max zones', checked: true },
  { section: 'Ancient Beasts', key: 'ancient100', label: '100 km inner zones', checked: true },
  { section: 'Ancient Beasts', key: 'ancientMarkers', label: 'Beast markers', checked: true },
  { section: 'Ancient Beasts', key: 'ancientLabels', label: 'Beast labels', checked: false },
  { section: 'Military', key: 'milSupreme', label: 'Supreme Command', checked: true },
  { section: 'Military', key: 'milBranch', label: 'Branch HQs', checked: true },
  { section: 'Military', key: 'milRegional', label: 'Regional Commands', checked: true },
  { section: 'Military', key: 'milBases', label: 'Joint Bases (JB-01..47)', checked: true },
  { section: 'Military', key: 'milMaelstrom', label: 'HRA Maelstroms (10)', checked: true },
  { section: 'Military', key: 'milAbyss', label: 'HRA Abyss (approx.)', checked: true },
  { section: 'Military', key: 'milLabels', label: 'Military labels', checked: false },
];

function buildLayerControl() {
  const control = L.control({ position: 'topright' });
  control.onAdd = function() {
    const div = L.DomUtil.create('div', 'map-panel layers-panel');
    L.DomEvent.disableClickPropagation(div);
    L.DomEvent.disableScrollPropagation(div);

    const sections = [...new Set(layerDefs.map(d => d.section))];
    let html = `<div class="panel-head">Layers</div>
      <div class="panel-actions">
        <button data-action="all">All</button>
        <button data-action="none">None</button>
        <button data-action="japan">Fit Japan</button>
        <button data-action="world">Fit World</button>
      </div>`;

    sections.forEach(section => {
      html += `<div class="layer-group"><div class="layer-group-title">${esc(section)}</div>`;
      layerDefs.filter(d => d.section === section).forEach(d => {
        html += `<div class="layer-row"><input type="checkbox" id="layer-${d.key}" data-layer="${d.key}" ${d.checked ? 'checked' : ''}><label for="layer-${d.key}">${esc(d.label)}</label></div>`;
      });
      html += `</div>`;
    });

    html += `<div class="layer-group"><div class="layer-group-title">JB Branch Filter</div>`;
    Object.keys(BRANCH_COLORS).forEach(branch => {
      html += `<div class="layer-row"><input type="checkbox" id="branch-${branch}" data-branch="${branch}"><label for="branch-${branch}"><span class="swatch" style="background:${BRANCH_COLORS[branch]}"></span>${esc(branch)}</label></div>`;
    });
    html += `<div style="color:#9fb0d0;font-size:10px;margin-top:4px;">Any selected branch. Leave all unchecked for all JBs.</div></div>`;

    div.innerHTML = html;

    div.querySelectorAll('input[data-layer]').forEach(input => {
      input.addEventListener('change', () => {
        const layer = layers[input.dataset.layer];
        if (!layer) return;
        if (input.checked) layer.addTo(map); else map.removeLayer(layer);
        if (input.dataset.layer === 'milBases' && input.checked) applyBranchFilter();
      });
    });

    div.querySelectorAll('input[data-branch]').forEach(input => {
      input.addEventListener('change', () => {
        if (selectedBranches().size > 0) {
          const jbInput = div.querySelector('input[data-layer="milBases"]');
          if (jbInput) jbInput.checked = true;
          layers.milBases.addTo(map);
        }
        applyBranchFilter();
      });
    });

    div.querySelector('[data-action="all"]').addEventListener('click', () => {
      div.querySelectorAll('input[data-layer]').forEach(input => { input.checked = true; layers[input.dataset.layer].addTo(map); });
      applyBranchFilter();
    });
    div.querySelector('[data-action="none"]').addEventListener('click', () => {
      div.querySelectorAll('input[data-layer]').forEach(input => { input.checked = false; map.removeLayer(layers[input.dataset.layer]); });
    });
    div.querySelector('[data-action="japan"]').addEventListener('click', () => {
      const pts = BASES.map(b => [b.lat, b.lon]).concat(FLEET.filter(f => f.kind !== 'fleet_abyss').map(f => [f.lat, f.lon]));
      map.fitBounds(L.latLngBounds(pts).pad(0.12));
    });
    div.querySelector('[data-action="world"]').addEventListener('click', () => {
      const pts = BASES.map(b => [b.lat, b.lon])
        .concat(FLEET.map(f => [f.lat, f.lon]))
        .concat(BEASTS.map(b => [b.lat, b.lon]));
      map.fitBounds(L.latLngBounds(pts).pad(0.12));
    });

    return div;
  };
  control.addTo(map);
}
buildLayerControl();

const info = L.control({ position: 'topleft' });
info.onAdd = function() {
  const div = L.DomUtil.create('div', 'map-panel info-box collapsed');
  L.DomEvent.disableClickPropagation(div);
  L.DomEvent.disableScrollPropagation(div);
  const tierRows = ANCIENT_TIERS.map(t => `<div><span class="swatch" style="background:${t[1]}"></span>${esc(t[0])}★</div>`).join('');
  const branchRows = Object.entries(BRANCH_COLORS).map(([k, v]) => `<div><span class="swatch" style="background:${v}"></span>${esc(k)}</div>`).join('');
  div.innerHTML = `
    <div class="info-head" role="button" tabindex="0" aria-expanded="false">
      <strong>SDD Bases / HRA Fleet + Ancient Beasts</strong>
      <button type="button" aria-label="Toggle information">+</button>
    </div>
    <div class="info-body">
      <p><strong>Military:</strong> SDC, branch HQs, 8 regional commands, JB-01–JB-47, 10 HRA Maelstroms, and HRA Abyss.</p>
      <p><strong>JB Branch Filter:</strong> select one or more branches to show only Joint Bases that contain them.</p>
      <p><strong>Ancient Beasts:</strong> 27 arrival zones only — not a global survivor count. Inner 100 km, outer 120 km max.</p>
      <p class="warn">Fleet positions are approximate planning markers. Abyss exact location is undisclosed. Overlapping Ancient Beast zones are not de-duplicated.</p>
      <div class="legend-grid">${tierRows}${branchRows}</div>
    </div>`;
  const head = div.querySelector('.info-head');
  const btn = div.querySelector('button');
  const toggle = () => {
    div.classList.toggle('collapsed');
    const collapsed = div.classList.contains('collapsed');
    head.setAttribute('aria-expanded', String(!collapsed));
    btn.textContent = collapsed ? '+' : '−';
  };
  head.addEventListener('click', toggle);
  head.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); toggle(); } });
  return div;
};
info.addTo(map);

const pts = BASES.map(b => [b.lat, b.lon])
  .concat(FLEET.map(f => [f.lat, f.lon]))
  .concat(BEASTS.map(b => [b.lat, b.lon]));
map.fitBounds(L.latLngBounds(pts).pad(0.12));
</script>
</body>
</html>
"""

HTML = HTML.replace("__DATA__", json.dumps(data, ensure_ascii=False))
(OUT / "combined_map.html").write_text(HTML, encoding="utf-8")
print("Wrote", OUT / "combined_map.html")
print("Bases:", len(bases), "Fleet:", len(fleet), "Beasts:", len(beasts))
print("Initial population:", f"{sum(b['population_100_120km'] for b in beasts):,}")
print("Final survivors:", f"{sum(b['final_survivors'] for b in beasts):,}")
