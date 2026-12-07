import os
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "photos")
PHOTOS = [
    ("1/1e", "Tokyo-metro_Suehirocho-STA_Platform1.jpg"),
    ("c/c9", "Suehirocho-Station-Exit1-After-renewal.jpg"),
    ("3/3f", "Suehirocho_Station_exit_3_-_July_1_2020_220pm.jpeg"),
    ("d/d3", "Tokyo-metro_Suehirocho-STA_Entrance-2.jpg"),
    ("1/1f", "Akasaka-mitsuke-STA_Platform1-2.jpg"),
    ("8/88", "Akasaka-mitsuke-STA_Platform3-4.jpg"),
    ("2/26", "Akasakamitsuke_inclined_elevator_gondra.jpg"),
]
os.makedirs(OUT, exist_ok=True)
for h, name in PHOTOS:
    url = f"https://upload.wikimedia.org/wikipedia/commons/thumb/{h}/{name}/1600px-{name}"
    dest = os.path.join(OUT, name)
    if os.path.exists(dest):
        print("exists ", name)
        continue
    req = urllib.request.Request(url, headers={"User-Agent": "URP535-student-project/1.0 (educational use)"})
    with urllib.request.urlopen(req, timeout=60) as r, open(dest, "wb") as f:
        f.write(r.read())
    print("saved  ", name)
