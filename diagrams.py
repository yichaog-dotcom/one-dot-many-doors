INK = "#1d1d1f"
GREY = "#86868b"
FAINT = "#d2d2d7"
BG = "#f5f5f7"
GINZA = "#FF9500"
MARU = "#F62E36"
BLUE = "#0071e3"
GREEN = "#1a9e5c"

FONT = "InterLocal, -apple-system, BlinkMacSystemFont, 'SF Pro Text', 'Helvetica Neue', Helvetica, Arial, sans-serif"


def _t(x, y, s, size=13, fill=INK, weight=400, anchor="middle", extra=""):
    return (f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{size}" fill="{fill}" '
            f'font-weight="{weight}" text-anchor="{anchor}" {extra}>{s}</text>')


def _elevator(x, y, on=True):
    c = GREEN if on else FAINT
    return (f'<g transform="translate({x},{y})"><rect x="-9" y="-9" width="18" height="18" rx="4" fill="{c}"/>'
            f'<path d="M-4 -1 L0 -5 L4 -1 Z M-4 2 L0 6 L4 2 Z" fill="#fff"/></g>')


def suehirocho_svg(destination="shibuya", step_free=False):
    east_on = destination == "shibuya"
    west_on = not east_on
    W, H = 600, 600
    p = [f'<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" role="img" '
         f'aria-label="Suehirocho Station plan diagram" style="width:100%;height:auto">']
    p.append(f'<rect width="{W}" height="{H}" rx="28" fill="{BG}"/>')

    p.append(f'<rect x="255" y="56" width="90" height="480" fill="#fff"/>')
    p.append(f'<rect x="24" y="270" width="552" height="60" fill="#fff"/>')
    p.append(_t(300, 44, "Chuo-dori", 13, GREY, 600))
    p.append(_t(34, 305, "Kuramaebashi-dori", 13, GREY, 600, "start"))

    for x in (288, 312):
        p.append(f'<line x1="{x}" y1="70" x2="{x}" y2="520" stroke="{GINZA}" stroke-width="3" stroke-dasharray="2 7" opacity=".5"/>')

    p.append(f'<rect x="262" y="120" width="18" height="330" rx="6" fill="{GINZA if west_on else FAINT}"/>')
    p.append(f'<rect x="320" y="120" width="18" height="330" rx="6" fill="{GINZA if east_on else FAINT}"/>')
    p.append(_t(271, 110, "2", 15, INK if west_on else GREY, 700))
    p.append(_t(329, 110, "1", 15, INK if east_on else GREY, 700))
    p.append(_t(300, 80, "↑ Ueno · Asakusa", 13, GREY, 500))
    p.append(_t(300, 476, "↓ Ginza · Shibuya", 13, GREY, 500))

    p.append(f'<line x1="282" y1="390" x2="318" y2="390" stroke="{MARU}" stroke-width="2" stroke-dasharray="4 4"/>')
    p.append(f'<circle cx="300" cy="390" r="10" fill="#fff" stroke="{MARU}" stroke-width="2"/>')
    p.append(f'<path d="M294.5 384.5 L305.5 395.5 M305.5 384.5 L294.5 395.5" stroke="{MARU}" stroke-width="2"/>')

    g1 = INK if east_on else FAINT
    g2 = INK if west_on else FAINT
    p.append(f'<rect x="364" y="226" width="44" height="18" rx="5" fill="#fff" stroke="{g1}" stroke-width="2"/>')
    p.append(f'<line x1="338" y1="235" x2="364" y2="235" stroke="{g1}" stroke-width="2"/>')
    p.append(_t(386, 218, "gate 1", 12, INK if east_on else GREY, 600))
    p.append(f'<rect x="192" y="356" width="44" height="18" rx="5" fill="#fff" stroke="{g2}" stroke-width="2"/>')
    p.append(f'<line x1="236" y1="365" x2="262" y2="365" stroke="{g2}" stroke-width="2"/>')
    p.append(_t(214, 392, "gate 2", 12, INK if west_on else GREY, 600))

    def lit(on, sf):
        return on and (sf or not step_free)

    ents = [("1", 460, 455, east_on, False, "stairs only"),
            ("2", 460, 150, east_on, True, "elevator · escalator"),
            ("3", 140, 455, west_on, False, "stairs only"),
            ("4", 140, 150, west_on, False, "stairs only")]
    for lab, x, y, on, sf, note in ents:
        L = lit(on, sf)
        c = GINZA if L else FAINT
        gx, gy = (386, 244) if x > 300 else (214, 356)
        p.append(f'<path d="M{x} {y} L{gx} {gy}" stroke="{c}" stroke-width="2.5" fill="none"/>')
        p.append(f'<circle cx="{x}" cy="{y}" r="21" fill="{c}"/>')
        p.append(_t(x, y + 6, lab, 18, "#fff" if L else GREY, 700))
        if x > 300:
            p.append(_t(x + 30, y - 2, f"Exit {lab}", 15, INK if L else GREY, 700, "start"))
            p.append(_t(x + 30, y + 16, note, 12, GREY, 500, "start"))
        else:
            p.append(_t(x - 30, y - 2, f"Exit {lab}", 15, INK if L else GREY, 700, "end"))
            p.append(_t(x - 30, y + 16, note, 12, GREY, 500, "end"))

    ev = west_on
    p.append(f'<path d="M140 228 L214 356" stroke="{GREEN if ev else FAINT}" stroke-width="2.5" fill="none"/>')
    p.append(_elevator(140, 228, on=ev))
    p.append(_t(122, 224, "elevator-only", 13, INK if ev else GREY, 700, "end"))
    p.append(_t(122, 240, "entrance", 13, INK if ev else GREY, 700, "end"))

    p.append(_elevator(460, 196, on=east_on))
    p.append(_t(560, 70, "N", 14, INK, 700))
    p.append(f'<path d="M560 76 L553 94 L560 89 L567 94 Z" fill="{INK}"/>')
    p.append(_t(24, 580, "Schematic, not to scale · Tokyo Metro 3D station map (May 2025), accessibility page",
                11, GREY, 400, "start"))
    p.append("</svg>")
    return "".join(p)


AKA_TRACK_Y = {1: 78, 2: 156, 3: 318, 4: 396}
AKA_LABEL = {1: "Ginza Line → Shibuya", 2: "Marunouchi Line → Shinjuku, Ogikubo",
             3: "Ginza Line → Tameike-sanno, Asakusa", 4: "Marunouchi Line → Ikebukuro"}


def akasaka_svg(choice="none", step_free=False, src=None, dst=None):
    if src is None:
        src = 1
        dst = {"across": 2, "down": 3}.get(choice)
    W, H = 600, 520
    p = [f'<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" role="img" '
         f'aria-label="Akasaka-mitsuke two-level platform diagram" style="width:100%;height:auto">']
    p.append(f'<defs><marker id="ahb" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="6" markerHeight="6" '
             f'orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="{BLUE}"/></marker></defs>')
    p.append(f'<rect width="{W}" height="{H}" rx="28" fill="{BG}"/>')

    def deck(y, floor, t1, t2):
        out = [_t(110, y - 22, floor, 13, GREY, 700, "start")]
        out.append(f'<line x1="40" y1="{y}" x2="560" y2="{y}" stroke="{GINZA}" stroke-width="6" stroke-linecap="round"/>')
        out.append(f'<rect x="40" y="{y + 10}" width="520" height="58" rx="10" fill="#fff" stroke="{FAINT}"/>')
        out.append(f'<line x1="40" y1="{y + 78}" x2="560" y2="{y + 78}" stroke="{MARU}" stroke-width="6" stroke-linecap="round"/>')
        out.append(_t(110, y + 33, t1, 14, INK, 600, "start"))
        out.append(_t(110, y + 57, t2, 14, INK, 600, "start"))
        return out

    p += deck(78, "B1F · UPPER FLOOR", "↑ Platform 1 · " + AKA_LABEL[1], "↓ Platform 2 · " + AKA_LABEL[2])
    p += deck(318, "B2F · LOWER FLOOR", "↑ Platform 3 · " + AKA_LABEL[3], "↓ Platform 4 · " + AKA_LABEL[4])

    sc = FAINT if step_free else GREY
    for x in (330, 390):
        p.append(f'<line x1="{x}" y1="160" x2="{x}" y2="314" stroke="{sc}" stroke-width="3" stroke-dasharray="6 5"/>')
    p.append(_t(360, 250, "stairs", 12, sc, 600))
    p.append(f'<line x1="70" y1="160" x2="70" y2="314" stroke="{GREEN}" stroke-width="3.5"/>')
    p.append(_elevator(70, 237, on=True))
    p.append(_t(88, 233, "elevator + escalator", 13, INK, 700, "start"))
    p.append(_t(88, 250, "Shibuya / Ogikubo end only", 12, GREY, 500, "start"))
    p.append(f'<line x1="545" y1="400" x2="545" y2="446" stroke="{GREEN}" stroke-width="3.5"/>')
    p.append(_elevator(545, 456, on=True))
    p.append(_t(530, 461, "elevator to Sanno-shita gate (B3F)", 12, GREY, 500, "end"))
    p.append(_t(40, 494, "← Shibuya / Ogikubo end", 12, GREY, 500, "start"))
    p.append(_t(560, 494, "Asakusa / Ikebukuro end →", 12, GREY, 500, "end"))

    ys = AKA_TRACK_Y[src]
    if dst and dst != src:
        yd = AKA_TRACK_Y[dst]
        same_floor = (src <= 2) == (dst <= 2)
        wrong = (src, dst) == (1, 2)
        if same_floor:
            p.append(f'<path d="M500 {ys} L500 {yd}" stroke="{BLUE}" stroke-width="3" fill="none" marker-end="url(#ahb)"/>')
            end_x, end_y = 500, yd
        else:
            xr = 54 if step_free else 344
            mid = 170 if src <= 2 else 304
            p.append(f'<path d="M500 {ys} L500 {mid} L{xr} {mid} L{xr} {yd}" stroke="{BLUE}" stroke-width="3" '
                     f'fill="none" stroke-linejoin="round" marker-end="url(#ahb)"/>')
            end_x, end_y = xr, yd
        p.append(f'<circle cx="{end_x}" cy="{end_y}" r="10" fill="{BLUE}" stroke="#fff" stroke-width="3"/>')
        col = MARU if wrong else GINZA
        msg = f"Platform {dst}: Marunouchi to Shinjuku. Wrong line." if wrong else f"Platform {dst} · {AKA_LABEL[dst]}"
        p.append(f'<rect x="120" y="410" width="360" height="34" rx="10" fill="#fff" stroke="{col}" stroke-width="1.5"/>')
        p.append(_t(300, 432, msg, 13, MARU if wrong else INK, 700))
    p.append(f'<circle cx="500" cy="{ys}" r="13" fill="{BLUE}" stroke="#fff" stroke-width="3"/>')
    p.append(_t(500, ys + 4, "you", 10, "#fff", 700))
    p.append(_t(40, 512, "Schematic, not to scale · Tokyo Metro 3D station map (Nov 2025), accessibility page",
                10, GREY, 400, "start"))
    p.append("</svg>")
    return "".join(p)


def network_cartoon_svg():
    W, H = 760, 230
    p = [f'<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="One point versus two floors">']
    p.append(f'<rect width="{W}" height="{H}" rx="28" fill="{BG}"/>')

    p.append(f'<line x1="60" y1="110" x2="320" y2="110" stroke="{GINZA}" stroke-width="7" stroke-linecap="round"/>')
    p.append(f'<line x1="190" y1="30" x2="190" y2="190" stroke="{MARU}" stroke-width="7" stroke-linecap="round"/>')
    p.append(f'<circle cx="190" cy="110" r="14" fill="#fff" stroke="{INK}" stroke-width="3"/>')
    p.append(_t(190, 215, "What the map and N02 store: one point", 12, GREY, 500))

    for y, c1, c2, lab in ((70, GINZA, MARU, "B1F  ·  1 Ginza → Shibuya   2 Marunouchi → Ogikubo"),
                           (150, GINZA, MARU, "B2F  ·  3 Ginza → Asakusa   4 Marunouchi → Ikebukuro")):
        p.append(f'<line x1="420" y1="{y - 14}" x2="720" y2="{y - 14}" stroke="{c1}" stroke-width="5" stroke-linecap="round"/>')
        p.append(f'<rect x="420" y="{y - 6}" width="300" height="14" rx="4" fill="#fff" stroke="{FAINT}"/>')
        p.append(f'<line x1="420" y1="{y + 16}" x2="720" y2="{y + 16}" stroke="{c2}" stroke-width="5" stroke-linecap="round"/>')
        p.append(_t(420, y + 40, lab, 11, INK, 500, "start"))
    p.append(_t(570, 215, "What is underground: two floors, four platforms", 12, GREY, 500))
    p.append(_t(370, 118, "→", 26, GREY, 300))
    p.append("</svg>")
    return "".join(p)
