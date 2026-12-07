import csv
import json
import math
import os
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "data", "raw")
OUT = os.path.join(ROOT, "data", "processed")

SUBWAY_OPERATORS = {"東京地下鉄": "Tokyo Metro", "東京都": "Toei"}
LINE_EN = {
    "3号線銀座線": ("Ginza", "#FF9500"),
    "4号線丸ノ内線": ("Marunouchi", "#F62E36"),
    "4号線丸ノ内線分岐線": ("Marunouchi", "#F62E36"),
    "2号線日比谷線": ("Hibiya", None),
    "5号線東西線": ("Tozai", None),
    "7号線南北線": ("Namboku", None),
    "8号線有楽町線": ("Yurakucho", None),
    "9号線千代田線": ("Chiyoda", None),
    "11号線半蔵門線": ("Hanzomon", None),
    "13号線副都心線": ("Fukutoshin", None),
}
BBOX = (139.60, 35.58, 139.92, 35.82)


def haversine_m(lon1, lat1, lon2, lat2):
    r = 6371008.8
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = p2 - p1, math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def in_bbox(lon, lat):
    return BBOX[0] <= lon <= BBOX[2] and BBOX[1] <= lat <= BBOX[3]


def line_label(jp):
    if jp in LINE_EN:
        return LINE_EN[jp][0]
    return jp


def main():
    stations = json.load(open(os.path.join(RAW, "mlit_stations.json"), encoding="utf-8"))
    sections = json.load(open(os.path.join(RAW, "mlit_sections.json"), encoding="utf-8"))

    sub_st = [s for s in stations if s["operator"] in SUBWAY_OPERATORS]
    sub_sec = [s for s in sections if s["operator"] in SUBWAY_OPERATORS]

    lines_fc = {"type": "FeatureCollection", "features": []}
    for s in sub_sec:
        coords = [[round(x, 5), round(y, 5)] for x, y in s["coordinates"]]
        if not any(in_bbox(x, y) for x, y in coords):
            continue
        name = line_label(s["line"])
        lines_fc["features"].append({
            "type": "Feature",
            "properties": {"line_jp": s["line"], "line": name,
                           "operator": SUBWAY_OPERATORS[s["operator"]],
                           "focus": name in ("Ginza", "Marunouchi")},
            "geometry": {"type": "LineString", "coordinates": coords},
        })

    st_fc = {"type": "FeatureCollection", "features": []}
    for s in sub_st:
        st_fc["features"].append({
            "type": "Feature",
            "properties": {"name_jp": s["name"], "line_jp": s["line"], "line": line_label(s["line"]),
                           "operator": SUBWAY_OPERATORS[s["operator"]]},
            "geometry": {"type": "Point", "coordinates": [s["lng"], s["lat"]]},
        })


    by_name = defaultdict(list)
    for s in sub_st:
        by_name[(s["name"], s["operator"])].append(s)
    multi_line = {k: v for k, v in by_name.items() if len(v) > 1}
    identical = []
    for (name, op), recs in multi_line.items():
        for i in range(len(recs)):
            for j in range(i + 1, len(recs)):
                d = haversine_m(recs[i]["lng"], recs[i]["lat"], recs[j]["lng"], recs[j]["lat"])
                if d < 1.0:
                    identical.append({"station": name, "lines": [recs[i]["line"], recs[j]["line"]]})

    akasaka = [s for s in sub_st if s["name"] == "赤坂見附"]
    ak_dist = haversine_m(akasaka[0]["lng"], akasaka[0]["lat"], akasaka[1]["lng"], akasaka[1]["lat"])


    ents = list(csv.DictReader(open(os.path.join(OUT, "entrances.csv"), encoding="utf-8")))
    e = {(r["station"], r["entrance"]): (float(r["lon"]), float(r["lat"])) for r in ents}
    d13 = haversine_m(*e[("Suehirocho", "1")], *e[("Suehirocho", "3")])
    d12 = haversine_m(*e[("Suehirocho", "1")], *e[("Suehirocho", "2")])
    sue_pt = [s for s in sub_st if s["name"] == "末広町"][0]
    sue_spread = max(haversine_m(sue_pt["lng"], sue_pt["lat"], *e[("Suehirocho", k)]) for k in "1234")


    gtfs_dir = os.path.join(RAW, "toei_gtfs")
    stops = list(csv.DictReader(open(os.path.join(gtfs_dir, "stops.txt"), encoding="utf-8-sig")))
    loc_types = defaultdict(int)
    for s in stops:
        loc_types[s.get("location_type") or "0"] += 1
    filled = {c: sum(1 for s in stops if (s.get(c) or "").strip()) for c in
              ("parent_station", "wheelchair_boarding", "level_id", "platform_code")}
    files = sorted(f for f in os.listdir(gtfs_dir) if f.endswith(".txt"))
    feed = list(csv.DictReader(open(os.path.join(gtfs_dir, "feed_info.txt"), encoding="utf-8-sig")))[0]

    stats = {
        "n02_subway_station_points": len(sub_st),
        "n02_tokyo_metro_points": sum(1 for s in sub_st if s["operator"] == "東京地下鉄"),
        "n02_toei_points": sum(1 for s in sub_st if s["operator"] == "東京都"),
        "n02_multi_line_station_names": len(multi_line),
        "n02_line_pairs_on_identical_coordinate": len(identical),
        "n02_identical_examples": identical[:12],
        "akasaka_mitsuke_ginza_vs_marunouchi_m": round(ak_dist, 2),
        "suehirocho_exit1_to_exit3_m": round(d13, 1),
        "suehirocho_exit1_to_exit2_m": round(d12, 1),
        "suehirocho_max_exit_distance_from_n02_point_m": round(sue_spread, 1),
        "toei_gtfs_feed_version": feed.get("feed_version"),
        "toei_gtfs_stops": len(stops),
        "toei_gtfs_location_types": dict(loc_types),
        "toei_gtfs_filled_columns": filled,
        "toei_gtfs_files": files,
        "toei_gtfs_has_levels_txt": "levels.txt" in files,
        "toei_gtfs_has_pathways_txt": "pathways.txt" in files,
    }

    json.dump(lines_fc, open(os.path.join(OUT, "network_lines.geojson"), "w", encoding="utf-8"), ensure_ascii=False)
    json.dump(st_fc, open(os.path.join(OUT, "network_stations.geojson"), "w", encoding="utf-8"), ensure_ascii=False)
    json.dump(stats, open(os.path.join(OUT, "stats.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(json.dumps(stats, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
