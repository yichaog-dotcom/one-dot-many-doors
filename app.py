import json
import os

import folium
import leafmap.foliumap as leafmap
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components
from streamlit_folium import st_folium

from story_text import PARAS
from diagrams import AKA_LABEL, akasaka_svg, network_cartoon_svg, suehirocho_svg

ROOT = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(ROOT, "data", "processed")
RAW = os.path.join(ROOT, "data", "raw")
PHOTOS = os.path.join(ROOT, "assets", "photos")

GINZA, MARU, INK, GREY, FAINT, GREEN, BLUE = "#FF9500", "#F62E36", "#1d1d1f", "#86868b", "#d2d2d7", "#1a9e5c", "#0071e3"

st.set_page_config(page_title="One Dot, Many Doors · Tokyo subway story map", page_icon="🚇", layout="wide")


st.markdown("""
<style>
@font-face { font-family: "InterLocal"; src: url("app/static/Inter.woff2") format("woff2"); font-weight: 100 900; font-display: swap; }
:root { --ink:#1d1d1f; --grey:#6e6e73; --faint:#d2d2d7; --tile:#f5f5f7; --blue:#0071e3;
        --font: "InterLocal", -apple-system, BlinkMacSystemFont, "SF Pro Text", "Helvetica Neue", "Segoe UI", Arial, sans-serif; }
html, body, [class*="css"], .stMarkdown, .stText, p, li, label, button, h1, h2, h3, table, div {
  font-family: var(--font) !important;
  color: var(--ink);
}
h1.hero, h2.sec { font-family: var(--font) !important; }
#MainMenu, header[data-testid="stHeader"], footer, [data-testid="stToolbar"], [data-testid="stDecoration"] { display:none !important; }
.block-container { max-width: 1080px; padding-top: 1.2rem; padding-bottom: 6rem; }
.nav { display:flex; justify-content:space-between; align-items:center; font-size:12px; color:var(--grey);
       border-bottom:1px solid #e8e8ed; padding:6px 0 12px 0; margin-bottom: 64px; }
.nav b { color: var(--ink); font-weight:600; font-size:13px; }
.eyebrow { font-size:15px; font-weight:600; color:var(--grey); letter-spacing:.01em; margin:0 0 10px 0; }
.eyebrow.g { color:#c76e00; } .eyebrow.m { color:#c4161e; } .eyebrow.a { color:#137a47; }
h1.hero { font-size: clamp(48px, 7vw, 88px); line-height:1.02; letter-spacing:-.03em; font-weight:700; margin:0 0 22px 0; }
h2.sec { font-size: clamp(34px, 4.6vw, 56px); line-height:1.06; letter-spacing:-.025em; font-weight:700; margin:0 0 18px 0; }
.lede { font-size: clamp(19px, 2vw, 24px); line-height:1.42; color:var(--grey); font-weight:500; max-width: 820px; margin:0 0 28px 0; }
.body { font-size:17px; line-height:1.6; color:var(--ink); max-width: 720px; margin: 0 0 18px 0; }
.small { font-size:12px; color:var(--grey); line-height:1.5; }
.spacer { height: 120px; } .spacer-s { height: 48px; }
.stat { background:var(--tile); border-radius:24px; padding:28px 26px; height:100%; }
.stat .n { font-size:52px; font-weight:700; letter-spacing:-.03em; line-height:1; margin-bottom:12px; }
.stat .d { font-size:15px; line-height:1.45; color:var(--grey); }
figure.ph { margin:0; } figure.ph img { width:100%; border-radius:22px; display:block; background:var(--tile); aspect-ratio: 3 / 2; object-fit:cover; }
figure.ph figcaption { font-size:13px; color:var(--grey); margin-top:10px; line-height:1.45; }
.maptitle { font-size:20px; font-weight:600; margin: 0 0 4px 0; letter-spacing:-.01em; }
.mapsub { font-size:14px; color:var(--grey); margin:0 0 12px 0; }
.result { border-radius:18px; padding:18px 20px; font-size:16px; line-height:1.5; margin-top:10px; }
.result.ok { background:#eef8f2; } .result.no { background:#fdeeee; } .result.info { background:var(--tile); }
div[data-testid="stSegmentedControl"] button, div[data-testid="stButtonGroup"] button { border-radius: 980px !important; }
.legend-row { display:flex; gap:18px; flex-wrap:wrap; font-size:13px; color:var(--grey); margin: 6px 0 0 0; }
.legend-row span i { display:inline-block; width:11px; height:11px; border-radius:50%; margin-right:6px; vertical-align:-1px; }
table.src { width:100%; border-collapse:collapse; font-size:14px; }
table.src td, table.src th { text-align:left; padding:12px 10px; border-bottom:1px solid #e8e8ed; vertical-align:top; line-height:1.45; }
table.src th { font-weight:600; color:var(--grey); font-size:12px; text-transform:uppercase; letter-spacing:.04em; }
a { color: var(--blue); text-decoration:none; }
</style>
""", unsafe_allow_html=True)


@st.cache_data
def load():
    ents = pd.read_csv(os.path.join(DATA, "entrances.csv"), dtype=str)
    for c in ("lat", "lon"):
        ents[c] = ents[c].astype(float)
    plats = pd.read_csv(os.path.join(DATA, "platforms.csv"), dtype=str)
    conns = pd.read_csv(os.path.join(DATA, "connections.csv"), dtype=str)
    lines = json.load(open(os.path.join(DATA, "network_lines.geojson"), encoding="utf-8"))
    stations = json.load(open(os.path.join(DATA, "network_stations.geojson"), encoding="utf-8"))
    stats = json.load(open(os.path.join(DATA, "stats.json"), encoding="utf-8"))
    roads = json.load(open(os.path.join(RAW, "osm_roads.json"), encoding="utf-8"))
    return ents, plats, conns, lines, stations, stats, roads


ENTS, PLATS, CONNS, LINES, STATIONS, STATS, ROADS = load()


_sue = ENTS[ENTS.station == "Suehirocho"].set_index("corner")
CORNER_ENT = {"SE": "1", "NE": "2", "SW": "3", "NW": "4"}
CORNER_PT = {c: (float(_sue.loc[c, "lat"]), float(_sue.loc[c, "lon"])) for c in CORNER_ENT}
CORNER_NAME = {"SE": "south-east corner", "NE": "north-east corner", "SW": "south-west corner", "NW": "north-west corner"}


def n02_point(name_jp, line_jp):
    for f in STATIONS["features"]:
        p = f["properties"]
        if p["name_jp"] == name_jp and p["line_jp"] == line_jp:
            return f["geometry"]["coordinates"][::-1]
    return None


PHOTO = {
    "sue_platform1": ("Tokyo-metro_Suehirocho-STA_Platform1.jpg", "1/1e",
                      "Platform 1 at Suehirocho, the side platform for trains to Shibuya.", "MaedaAkihiko", "CC0"),
    "sue_exit1": ("Suehirocho-Station-Exit1-After-renewal.jpg", "c/c9",
                  "Exit 1, south-east corner. It leads only to Platform 1 (Shibuya).", "Kansai-good", "CC BY-SA 4.0"),
    "sue_exit3": ("Suehirocho_Station_exit_3_-_July_1_2020_220pm.jpeg", "3/3f",
                  "Exit 3, south-west corner, across Chuo-dori. It leads only to Platform 2 (Asakusa).", "Nesnad", "CC BY 4.0"),
    "sue_exit2": ("Tokyo-metro_Suehirocho-STA_Entrance-2.jpg", "d/d3",
                  "Exit 2, north-east corner: the only step-free way to Platform 1.", "MaedaAkihiko", "CC0"),
    "aka_p12": ("Akasaka-mitsuke-STA_Platform1-2.jpg", "1/1f",
                "Upper floor (B1F): Ginza Line to Shibuya on one side, Marunouchi Line to Shinjuku on the other.",
                "MaedaAkihiko", "CC BY-SA 4.0"),
    "aka_p34": ("Akasaka-mitsuke-STA_Platform3-4.jpg", "8/88",
                "Lower floor (B2F): Ginza Line to Asakusa beside the Marunouchi Line to Ikebukuro.",
                "MaedaAkihiko", "CC BY-SA 4.0"),
    "aka_incline": ("Akasakamitsuke_inclined_elevator_gondra.jpg", "2/26",
                    "An inclined elevator inside the Akasaka-mitsuke station complex (2025).",
                    "ブルーノ・プラス", "CC BY 4.0"),
}


def photo(key):
    fname, h, cap, by, lic = PHOTO[key]
    local = os.path.join(PHOTOS, fname)
    page = f"https://commons.wikimedia.org/wiki/File:{fname}"
    if os.path.exists(local):
        st.image(local, use_container_width=True)
        st.markdown(f'<div class="small">{cap} Photo: {by}, {lic}, via <a href="{page}">Wikimedia Commons</a>.</div>',
                    unsafe_allow_html=True)
        return
    src = f"https://upload.wikimedia.org/wikipedia/commons/thumb/{h}/{fname}/1280px-{fname}"
    st.markdown(f'<figure class="ph"><img src="{src}" alt="{cap}" loading="lazy"/>'
                f'<figcaption>{cap} Photo: {by}, {lic}, via <a href="{page}">Wikimedia Commons</a>.</figcaption></figure>',
                unsafe_allow_html=True)


def meters(p, q):
    import math
    r = 6371008.8
    la1, la2 = math.radians(p[0]), math.radians(q[0])
    dl, dp = math.radians(q[1] - p[1]), la2 - la1
    h = math.sin(dp / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(h))


def para(i):
    p = PARAS[i]
    if not p["text"]:
        return ""
    lead = f"<b>{p['bold']}</b> " if p["bold"] else ""
    return f'<p class="{p["cls"]}">{lead}{p["text"]}</p>'


def html(s):
    if s:
        st.markdown(s, unsafe_allow_html=True)


def svg(s):
    st.markdown(f'<div style="width:100%">{s}</div>', unsafe_allow_html=True)


def show_map(m, height):
    components.html(m.get_root().render(), height=height)


def base_map(center, zoom, tiles=True):
    m = leafmap.Map(center=center, zoom=zoom, draw_control=False, measure_control=False,
                    fullscreen_control=False, search_control=False, layers_control=False,
                    scale_control=True, attribution_control=True, toolbar_control=False,
                    locate_control=False, minimap_control=False, google_map=None)

    for k in list(m._children):
        if k.startswith("openstreetmap") or "tile_layer" in k:
            del m._children[k]
    m.get_root().header.add_child(folium.Element(
        "<style>.leaflet-container{background:#ffffff !important;font-family:Helvetica,Arial,sans-serif}</style>"))
    if tiles:
        folium.TileLayer("CartoDB positron", name="Base", control=False,
                         attr="© OpenStreetMap contributors © CARTO").add_to(m)
    return m


def add_roads(m, roads):
    for r in roads:
        w = {"trunk": 16, "secondary": 13, "tertiary": 10}.get(r["h"], 6)
        folium.PolyLine([(y, x) for x, y in r["c"]], color="#e3e3e8", weight=w, opacity=1,
                        tooltip=r["n"] or None).add_to(m)


def label(m, lat, lon, text, color=INK, size=12, weight=600, dx=0, dy=0):
    folium.Marker((lat, lon), icon=folium.DivIcon(
        icon_size=(220, 20), icon_anchor=(-8 - dx, 8 + dy),
        html=f'<div style="font:{weight} {size}px -apple-system,Helvetica,Arial;color:{color};white-space:nowrap">{text}</div>'
    )).add_to(m)


def grey_line_style(feature):
    return {"color": "#b8b8be", "weight": 2.5, "opacity": .8}


def study_line_style(feature):
    if feature["properties"]["line"] == "Ginza":
        color = GINZA
    else:
        color = MARU
    return {"color": color, "weight": 5, "opacity": .95}


def network_map():
    m = base_map((35.6905, 139.7560), 13, tiles=False)
    other_lines = []
    focus_lines = []
    for f in LINES["features"]:
        if f["properties"]["focus"]:
            focus_lines.append(f)
        else:
            other_lines.append(f)
    others = {"type": "FeatureCollection", "features": other_lines}
    focus = {"type": "FeatureCollection", "features": focus_lines}
    folium.GeoJson(others, style_function=grey_line_style,
                   tooltip=folium.GeoJsonTooltip(["line", "operator"], aliases=["Line", "Operator"])).add_to(m)
    folium.GeoJson(focus, style_function=study_line_style,
                   tooltip=folium.GeoJsonTooltip(["line", "operator"], aliases=["Line", "Operator"])).add_to(m)
    for f in STATIONS["features"]:
        lon, lat = f["geometry"]["coordinates"]
        p = f["properties"]
        folium.CircleMarker((lat, lon), radius=3, color="#ffffff", weight=1, fill=True, fill_color="#6e6e73",
                            fill_opacity=1, tooltip=f'{p["name_jp"]} · {p["line"]} (N02 point)').add_to(m)
    for name_jp, en, line_jp, dx in (("末広町", "Suehirocho", "3号線銀座線", 0),
                                     ("赤坂見附", "Akasaka-mitsuke", "3号線銀座線", 0)):
        lat, lon = n02_point(name_jp, line_jp)
        folium.CircleMarker((lat, lon), radius=11, color=INK, weight=3, fill=True, fill_color="#fff",
                            fill_opacity=1, tooltip=f"{en}: one N02 point per line").add_to(m)
        label(m, lat, lon, en, INK, 14, 700, dx=6)
    m.add_legend(title="Tokyo subway in MLIT N02 (2024)", legend_dict={
        "Ginza Line": GINZA, "Marunouchi Line": MARU, "Other Tokyo Metro / Toei lines": "#b8b8be",
        "N02 station point (one per line)": "#6e6e73"}, position="bottomright", draggable=False)
    return m


def suehirocho_map(destination, step_free, start=None, target=None):
    m = base_map((35.70290, 139.77175), 18, tiles=False)
    add_roads(m, ROADS["suehirocho"])
    label(m, 35.70420, 139.77188, "Chuo-dori", GREY, 12, 500)
    label(m, 35.70302, 139.77440, "Kuramaebashi-dori", GREY, 12, 500, dy=-2)
    lat, lon = n02_point("末広町", "3号線銀座線")
    folium.CircleMarker((lat, lon), radius=14, color=INK, weight=2, dash_array="4 4", fill=False,
                        tooltip="Where N02 puts Suehirocho (one point)").add_to(m)
    want = "1" if destination == "shibuya" else "2"
    sub = ENTS[ENTS.station == "Suehirocho"]
    for _, r in sub.iterrows():
        on = r.platforms_reached == want and (not step_free or r.step_free == "yes")
        c = GINZA if on else "#c7c7cc"
        folium.CircleMarker((r.lat, r.lon), radius=15, color="#fff", weight=3, fill=True, fill_color=c,
                            fill_opacity=1, tooltip=(f"Exit {r.entrance}: {r.direction_reached}. "
                                                     f"{r.step_free_note}. Coordinates: {r.coord_source}")).add_to(m)
        folium.Marker((r.lat, r.lon), icon=folium.DivIcon(icon_size=(30, 30), icon_anchor=(5, 9),
                      html=f'<div style="font:700 14px -apple-system,Helvetica;color:#fff">{r.entrance}</div>')).add_to(m)
    if start is not None:
        s_lat, s_lon = CORNER_PT[start]
        folium.CircleMarker((s_lat, s_lon), radius=9, color=BLUE, weight=3, fill=True, fill_color="#fff",
                            fill_opacity=1, tooltip=f"You are here ({CORNER_NAME[start]})").add_to(m)
        label(m, s_lat, s_lon, "you", BLUE, 12, 700, dx=8)
        if target is not None:
            t = sub[sub.entrance == target].iloc[0]
            folium.PolyLine([(s_lat, s_lon), (t.lat, t.lon)], color=BLUE, weight=4, dash_array="6 6",
                            opacity=.9, tooltip="Straight-line walk to the entrance").add_to(m)
    sw = 'display:inline-block;width:14px;height:14px;border-radius:50%;vertical-align:middle;margin-right:7px;'
    legend = (
        '<div style="position:fixed;right:12px;bottom:28px;z-index:9999;background:rgba(255,255,255,.94);'
        'border:1px solid #d2d2d7;border-radius:8px;padding:8px 11px;font:12px -apple-system,Helvetica,Arial;'
        'color:#1d1d1f;line-height:1.9">'
        '<div style="font-weight:700;margin-bottom:2px">Suehirocho entrances</div>'
        f'<div><span style="{sw}background:{GINZA}"></span>Leads to your platform</div>'
        f'<div><span style="{sw}background:#c7c7cc"></span>Leads to the other platform (or has stairs only)</div>'
        f'<div><span style="{sw}border:2px dashed {INK};width:10px;height:10px"></span>'
        'Station point in the national data (MLIT N02)</div></div>')
    m.get_root().html.add_child(folium.Element(legend))
    return m


html('<div class="nav"><span>URP 535 · Final Project</span></div>')


html('<p class="eyebrow">A story map of three decisions a rider makes on foot</p>')
html('<h1 class="hero">One dot.<br>Many doors.</h1>')
html(para(0))
photo("sue_platform1")
html('<div class="spacer-s"></div>')

c1, c2, c3 = st.columns(3, gap="medium")
with c1:
    html(f'<div class="stat"><div class="n">{STATS["akasaka_mitsuke_ginza_vs_marunouchi_m"]:.0f} m</div>'
         '<div class="d">In the national data, the Ginza Line and the Marunouchi Line of Akasaka-mitsuke are located '
         'exactly at the same spot. Underground, they are on different floors.</div></div>')
with c2:
    html(f'<div class="stat"><div class="n">{STATS["toei_gtfs_location_types"].get("0", 0)}/{STATS["toei_gtfs_stops"]}</div>'
         '<div class="d">In the official transit data of Toei Subway, each stop is just a point. None of the stops '
         'indicate where the entrance, floor or corridor is.</div></div>')
with c3:
    html(f'<div class="stat"><div class="n">{STATS["suehirocho_exit1_to_exit3_m"]:.0f} m</div>'
         '<div class="d">In Suehirocho, Exit 1 and Exit 3 are just this far apart, across the street. But they will take '
         'you to platforms heading in opposite directions, and these two platforms will never be connected.</div></div>')


html('<div class="spacer"></div>')
html('<h2 class="sec">The national dataset stores a station as one point.</h2>')
html(para(1))
html(para(2))
html('<p class="maptitle">Tokyo\'s subway as N02 records it</p>'
     '<p class="mapsub">Hover over a line or a dot. Each grey dot is one line at one station; the two circled stations are the cases in this story.</p>')
STUDY = {"Suehirocho": n02_point("末広町", "3号線銀座線"), "Akasaka-mitsuke": n02_point("赤坂見附", "3号線銀座線")}
clicked = st_folium(network_map(), height=520, use_container_width=True, key="netmap",
                    returned_objects=["last_object_clicked"])
pt = (clicked or {}).get("last_object_clicked")
if pt and pt != st.session_state.get("last_click"):
    st.session_state["last_click"] = pt
    near = None
    near_dist = None
    for name in STUDY:
        d = meters((pt["lat"], pt["lng"]), STUDY[name])
        if near_dist is None or d < near_dist:
            near = name
            near_dist = d
    if near_dist < 150:
        st.session_state["picked"] = near
html('<div class="spacer-s"></div>')
html('<p class="maptitle">Open the dot</p><p class="mapsub">Click a circled station on the map, or choose one here, '
     'to see what the single point contains.</p>')
picked = st.segmented_control("Station", ["Suehirocho", "Akasaka-mitsuke"], key="picked", label_visibility="collapsed")
if picked == "Suehirocho":
    o1, o2 = st.columns([1, 1.1], gap="large")
    with o1:
        html(para(3))
    with o2:
        svg(suehirocho_svg("shibuya", False))
elif picked == "Akasaka-mitsuke":
    o1, o2 = st.columns([1, 1.1], gap="large")
    with o1:
        html(para(4))
    with o2:
        svg(akasaka_svg("none", False))
else:
    html('<div class="result info">The map shows the network as the national dataset stores it. Pick a station to open its point.</div>')
html('<div class="spacer-s"></div>')
svg(network_cartoon_svg())


html('<div class="spacer"></div>')
html('<h2 class="sec">Which corner?</h2>')
html(para(5))
html(para(6))
html(para(7))

dest_label = st.segmented_control("Where is the rider going?", ["Ginza · Shibuya-bound", "Ueno · Asakusa-bound"],
                                  default="Ginza · Shibuya-bound", key="dest")
dest = "asakusa" if dest_label and dest_label.startswith("Ueno") else "shibuya"
m1, m2 = st.columns([1.05, 1], gap="large")
with m1:
    html('<p class="maptitle">Suehirocho: four entrances, two separate platforms</p>'
         '<p class="mapsub">Entrance positions from OpenStreetMap; which platform each one reaches from Tokyo Metro\'s station map.</p>')
    show_map(suehirocho_map(dest, False), 470)
with m2:
    html('<p class="maptitle">Inside the station</p><p class="mapsub">Plan view, north up.</p>')
    svg(suehirocho_svg(dest, False))
if dest == "shibuya":
    html('<div class="result ok">Use <b>Exit 1 or Exit 2</b> on the east side of Chuo-dori. They lead to Platform 1, '
         'where trains leave for Kanda, Ginza and Shibuya.</div>')
else:
    html('<div class="result ok">Use <b>Exit 3 or Exit 4</b> on the west side of Chuo-dori. They lead to Platform 2, '
         'where trains leave for Ueno and Asakusa.</div>')
html('<div class="spacer-s"></div>')
html(para(8))
p1, p2 = st.columns(2, gap="medium")
with p1:
    photo("sue_exit1")
with p2:
    photo("sue_exit3")


html('<div class="spacer"></div>')
html('<h2 class="sec">Which floor?</h2>')
html(para(9))
html(para(10))
html(para(11))
choice_label = st.segmented_control("The rider is standing on Platform 1. What should the rider do?",
                                    ["Walk across the platform", "Go down one floor"], default=None, key="choice")
choice = {"Walk across the platform": "across", "Go down one floor": "down"}.get(choice_label, "none")
html('<p class="maptitle">Akasaka-mitsuke: two floors, four platforms</p>'
     '<p class="mapsub">Seen along the platforms. Platform numbers and directions from Tokyo Metro\'s station map. '
     'In N02, all of this is one coordinate.</p>')
html(f'<div style="max-width:780px">{akasaka_svg(choice, False)}</div>')
if choice == "across":
    html('<div class="result no">Walking across leads to <b>Platform 2</b>, the Marunouchi Line toward Shinjuku and '
         'Ogikubo. A rider who boards here leaves the Ginza Line entirely.</div>')
elif choice == "down":
    html('<div class="result ok">Going down to the lower floor leads to <b>Platform 3</b>, the Ginza Line toward '
         'Asakusa. Its next stop is Tameike-sanno, which is where the rider wanted to be.</div>')
else:
    html('<div class="result info">Choose an answer above to see where each move leads.</div>')
html('<div class="spacer-s"></div>')
q1, q2 = st.columns(2, gap="medium")
with q1:
    photo("aka_p12")
with q2:
    photo("aka_p34")


html('<div class="spacer"></div>')
html('<h2 class="sec">Without stairs.</h2>')
html(para(12))
html(para(13))
sf = st.toggle("Show only step-free routes", value=True, key="sf")
s1, s2 = st.columns([1.1, 1], gap="large")
with s1:
    html('<p class="maptitle">Suehirocho, toward Shibuya</p><p class="mapsub">Entrances that reach Platform 1.</p>')
    show_map(suehirocho_map("shibuya", sf), 430)
with s2:
    html('<div class="spacer-s"></div>')
    if sf:
        html(f'<div class="result info">Platform 1 has one step-free entrance: the elevator at <b>Exit 2</b> on the '
             f'north-east corner. A wheelchair user coming up the east sidewalk from Akihabara passes Exit 1 and '
             f'continues about {STATS["suehirocho_exit1_to_exit2_m"]:.0f} m to reach it. Platform 2, toward Asakusa, '
             f'has its own elevator-only entrance on the west side.</div>')
    else:
        html('<div class="result info">With stairs allowed, both east-side exits work: Exit 1 and Exit 2 each lead to '
             'Platform 1.</div>')
html('<div class="spacer-s"></div>')
html('<p class="maptitle">Akasaka-mitsuke, going down a floor</p><p class="mapsub">Step-free links between the two floors.</p>')
html(f'<div style="max-width:780px">{akasaka_svg("down", sf)}</div>')
if sf:
    html('<div class="result info">The floors are joined step-free only by the elevator at the <b>Shibuya and Ogikubo '
         'end</b> of the platforms. A rider in a wheelchair who stepped off mid-platform must first travel to that end, '
         'the opposite end from the elevator that serves the Sanno-shita gate.</div>')
else:
    html('<div class="result info">With stairs allowed, the stairways along the platform offer several ways down.</div>')
html('<div class="spacer-s"></div>')
html(para(14))
r1, r2 = st.columns(2, gap="medium")
with r1:
    photo("sue_exit2")
with r2:
    photo("aka_incline")


html('<div class="spacer"></div>')
html('<h2 class="sec">Plan your own walk.</h2>')
html(para(15))
which = st.segmented_control("Station", ["Suehirocho", "Akasaka-mitsuke"], default="Suehirocho", key="plan_station")
if which == "Akasaka-mitsuke":
    pa, pb, pc = st.columns(3, gap="medium")
    opts = {f"Platform {k} · {v}": k for k, v in AKA_LABEL.items()}
    with pa:
        s_lab = st.selectbox("I am standing on", list(opts), index=0, key="aka_src")
    with pb:
        d_lab = st.selectbox("I need", list(opts), index=2, key="aka_dst")
    with pc:
        aka_sf = st.toggle("I cannot use stairs", value=False, key="aka_sf")
    s_p, d_p = opts[s_lab], opts[d_lab]
    html(f'<div style="max-width:780px">{akasaka_svg(step_free=aka_sf, src=s_p, dst=d_p)}</div>')
    if s_p == d_p:
        html('<div class="result ok">You are already on the right platform.</div>')
    elif (s_p <= 2) == (d_p <= 2):
        html(f'<div class="result ok">Walk across the island platform to <b>Platform {d_p}</b>. It takes a few steps and '
             f'no stairs.</div>')
    elif aka_sf:
        html(f'<div class="result info">Go to the <b>Shibuya and Ogikubo end</b> of the platform and take the elevator to '
             f'the {"lower" if d_p > 2 else "upper"} floor, then step onto <b>Platform {d_p}</b>. It is the only step-free '
             f'link between the two floors.</div>')
    else:
        html(f'<div class="result info">Take any of the stairways along the platform '
             f'{"down" if d_p > 2 else "up"} one floor to <b>Platform {d_p}</b>. If you need an elevator, it is at the '
             f'Shibuya and Ogikubo end.</div>')
else:
    pa, pb, pc = st.columns(3, gap="medium")
    corner_opts = {"South-east corner (Akihabara side, east)": "SE", "North-east corner (Okachimachi side, east)": "NE",
                   "South-west corner (Akihabara side, west)": "SW", "North-west corner (Okachimachi side, west)": "NW"}
    with pa:
        c_lab = st.selectbox("I am standing at", list(corner_opts), index=2, key="sue_corner")
    with pb:
        g_lab = st.selectbox("I am going", ["Toward Ginza and Shibuya", "Toward Ueno and Asakusa"], key="sue_dir")
    with pc:
        sue_sf = st.toggle("I cannot use stairs", value=False, key="sue_sf")
    corner = corner_opts[c_lab]
    dest_p = "1" if g_lab.startswith("Toward Ginza") else "2"
    east_needed = dest_p == "1"
    on_east = corner in ("SE", "NE")
    cands = ENTS[(ENTS.station == "Suehirocho") & (ENTS.platforms_reached == dest_p)]
    if sue_sf:
        cands = cands[cands.step_free == "yes"]
    target = None
    if len(cands):
        here = CORNER_PT[corner]
        cands = cands.assign(d=[meters(here, (r.lat, r.lon)) for _, r in cands.iterrows()]).sort_values("d")
        target = cands.iloc[0].entrance
        dist = cands.iloc[0].d
    m1, m2 = st.columns([1.1, 1], gap="large")
    with m1:
        show_map(suehirocho_map("shibuya" if east_needed else "asakusa", sue_sf, start=corner, target=target), 440)
    with m2:
        html('<div class="spacer-s"></div>')
        cross = (on_east != east_needed)
        if target is None:
            html('<div class="result info">Platform 2 has no step-free street entrance among the numbered exits. Use the '
                 '<b>elevator-only entrance on the west side</b>, between Exits 3 and 4. Open data does not record its '
                 'exact position, so the map cannot draw the walk.' +
                 (' You first need to <b>cross Chuo-dori</b> to the west side.' if on_east else '') + '</div>')
        elif target == CORNER_ENT[corner]:
            html(f'<div class="result ok">Use <b>Exit {target}</b>, right where you are standing. It leads to '
                 f'Platform {dest_p}.</div>')
        else:
            html(f'<div class="result {"no" if cross else "ok"}">Use <b>Exit {target}</b>, about <b>{dist:.0f} m</b> away in a '
                 f'straight line.' + (' You need to <b>cross Chuo-dori</b> first: the entrance on your corner leads to the '
                 'platform for the other direction.' if cross else '') + '</div>')
        html('<p class="small" style="margin-top:12px">Distances are straight lines between entrance coordinates from '
             'OpenStreetMap; the real walk includes crosswalks. Each corner is located at the entrance that stands on it.</p>')


html('<div class="spacer"></div>')
html('<h2 class="sec">The details exist.<br>They are stored where data cannot reach them.</h2>')
html(para(16))
html(para(17))
html(para(18))


html('<div class="spacer"></div>')
html('<h2 class="sec">Every line on the diagrams has a source.</h2>')
html("""
<table class="src">
<tr><th>Layer</th><th>Source</th><th>Why this source</th></tr>
<tr><td>Network lines and station points</td><td>MLIT National Land Numerical Information, Railway N02 (2024), via antfu/mlit-json</td>
<td>The national base layer. Using it shows what the standard dataset records, not what I would like it to record.</td></tr>
<tr><td>Which entrance reaches which platform; floors; elevators</td><td>Tokyo Metro 3D station maps (Suehirocho, May 2025; Akasaka-mitsuke, Nov 2025) and accessibility pages, read on 6 Dec 2026</td>
<td>The operator is the only party that documents the inside of the station. I recorded one row per connection with its source.</td></tr>
<tr><td>Entrance coordinates</td><td>OpenStreetMap (subway_entrance nodes)</td>
<td>The operator gives no coordinates. OSM positions agree with the operator's map: east-side exits 1 and 2, west-side exits 3 and 4.</td></tr>
<tr><td>Street context</td><td>OpenStreetMap roads, named streets only</td>
<td>Drawn as vectors so the station maps stay legible without a busy basemap.</td></tr>
<tr><td>What GTFS records</td><td>Toei Subway GTFS (ODPT, feed version 20261120)</td>
<td>The publicly downloadable official feed for a Tokyo subway operator.</td></tr>
</table>""")
html('<div class="spacer-s"></div>')
d1, d2, d3 = st.columns(3)
with d1:
    st.download_button("Entrances (CSV)", ENTS.to_csv(index=False), "entrances.csv", "text/csv", use_container_width=True)
with d2:
    st.download_button("Platforms (CSV)", PLATS.to_csv(index=False), "platforms.csv", "text/csv", use_container_width=True)
with d3:
    st.download_button("Connections (CSV)", CONNS.to_csv(index=False), "connections.csv", "text/csv", use_container_width=True)
with st.expander("See the connection table"):
    st.dataframe(CONNS, use_container_width=True, hide_index=True)

html('<div class="spacer"></div>')
html('<p class="small">Sources: MLIT 国土数値情報 鉄道データ N02 (2024); Tokyo Metro station pages, 3D station maps and '
     'exit.json; OpenStreetMap contributors (ODbL); Toei Transportation GTFS via ODPT; Trafficnews (2016) on the 1938 '
     'layout of Akasaka-mitsuke; Vertesi, J. (2008), "Mind the Gap," <i>Social Studies of Science</i> 38(1); '
     'Liang, X. and Schulz, D., "Reconstructing New York City Subway System from the Perspective of ADA Accessibility" '
     '(project page). Photos from Wikimedia Commons under the licences named in each caption. '
     'Diagrams are schematic and not to scale; station facts were checked on 6 Dec 2026.</p>')
