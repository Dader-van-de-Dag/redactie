#!/usr/bin/env python3
"""Proefweek Detective Duif 2.0: elke dag een andere speurtechniek, één vaste vorm.

Prototype. Maakt per zaak dia's van 1080x1350 (zaak, opgelost, echt gebeurd)
en controleert per techniek of er precies één goed antwoord is.

Gebruik:  python3 duif2.py uitmap/          proefweek tekenen
          python3 duif2.py --test 60        elke techniek 60 keer maken en nakijken
"""
import asyncio, collections, html, itertools, json, math, os, pathlib, random, re, sys

REPO = pathlib.Path(__file__).resolve().parent.parent
FONTS = REPO / "assets" / "fonts"
TW = REPO / "assets" / "twemoji"
DUIF = (REPO / "assets" / "duif.svg").read_text(encoding="utf-8")
OGEN = {
    "normaal": None,
    "verdacht": '<g class="oog"><circle cx="150" cy="82" r="9" fill="#E8862A" stroke="#1A1A1A" stroke-width="3"/><circle cx="152" cy="84" r="4" fill="#1A1A1A"/><path d="M140 82 a10 10 0 0 1 20 0 z" fill="#9AA1AB" stroke="#1A1A1A" stroke-width="3"/></g>',
    "blij": '<g class="oog"><path d="M142 85 q8 -9 16 0" fill="none" stroke="#1A1A1A" stroke-width="5" stroke-linecap="round"/></g>',
}
INK, PAPIER, ROOD, WIT, NACHT = "#1A1A1A", "#EFEBE3", "#C8102E", "#F7F4EE", "#223450"
SW, SH = 984, 740  # maat van het speelveld


def e(t):
    return html.escape(str(t))


def duif_svg(stemming="normaal"):
    v = OGEN.get(stemming)
    return DUIF if not v else re.sub(r'<g class="oog">.*?</g>', v, DUIF, count=1, flags=re.S)


def emo(code, x, y, s, flip=False, rot=0, ink=None, cls="", style=""):
    """Emoji-tekening met inktrand. x,y = midden, s = grootte in px."""
    if ink is None:
        ink = max(2.0, min(4.5, s / 42))
    t = f"translate(-50%,-50%) rotate({rot}deg) scaleX({-1 if flip else 1})"
    f = (f"filter:drop-shadow({ink}px 0 0 {INK}) drop-shadow(-{ink}px 0 0 {INK}) "
         f"drop-shadow(0 {ink}px 0 {INK}) drop-shadow(0 -{ink}px 0 {INK});") if ink else ""
    return (f'<img class="e {cls}" src="file://{TW}/{code}.svg" '
            f'style="left:{x:.0f}px;top:{y:.0f}px;width:{s:.0f}px;height:{s:.0f}px;transform:{t};{f}{style}">')


def cirkel(x, y, rx, ry=None, dik=10):
    """Rode viltstiftcirkel om het antwoord."""
    ry = ry or rx
    return (f'<svg class="cirkel" style="left:{x - rx - 20:.0f}px;top:{y - ry - 20:.0f}px" width="{2 * rx + 40:.0f}" height="{2 * ry + 40:.0f}" '
            f'viewBox="{-rx - 20:.0f} {-ry - 20:.0f} {2 * rx + 40:.0f} {2 * ry + 40:.0f}">'
            f'<ellipse rx="{rx}" ry="{ry}" fill="none" stroke="{WIT}" stroke-width="{dik + 8}"/>'
            f'<ellipse rx="{rx}" ry="{ry}" fill="none" stroke="{ROOD}" stroke-width="{dik}" transform="rotate(-18)"/>'
            f'<ellipse rx="{rx + 7}" ry="{max(4, ry - 5)}" fill="none" stroke="{ROOD}" stroke-width="{dik * .45:.1f}" transform="rotate(9)" opacity=".8"/></svg>')


def sneeuw(r, n, y0, y1):
    return "".join(f'<circle cx="{r.uniform(8, SW - 8):.0f}" cy="{r.uniform(y0, y1):.0f}" r="{r.uniform(2.5, 5):.1f}" fill="{WIT}" opacity="{r.uniform(.45, .95):.2f}"/>' for _ in range(n))


# ------------------------------------------------------------------ 1  ZOEK 'M
def zoek(seed, doel="1f998", lijkt=("1f407", "1f43f", "1f415"), opl=False, zicht=(.40, .72)):
    """Winterbos. Het doel zit half achter een boom; drie dieren die erop lijken lopen vrij rond."""
    for extra in range(400):
        r = random.Random(seed * 1000 + extra)
        rijen = [(170, 76, 8), (276, 108, 7), (404, 146, 6), (556, 184, 5), (716, 220, 4)]  # voet-y, maat, aantal
        dingen = []
        for ri, (voet, s, n) in enumerate(rijen):
            stap = SW / n
            for i in range(n):
                dingen.append(dict(code="1f332" if r.random() < .8 else "1f333", x=stap * (i + .5) + r.uniform(-.2, .2) * stap,
                                   voet=voet + r.uniform(-12, 12), s=s * r.uniform(.92, 1.1), soort="boom", rij=ri))
        for d, c in zip(r.sample([d for d in dingen if d["rij"] in (0, 1, 2)], 3), ["1f3e0", "1f3e1", "1f3e0"]):
            d.update(code=c, soort="huis")
        for d in r.sample([d for d in dingen if d["rij"] in (2, 3) and d["soort"] == "boom"], 2):
            d.update(code="26c4", soort="pop", s=d["s"] * .76)
        kand = [d for d in dingen if d["code"] == "1f332" and d["rij"] in (2, 3) and 150 < d["x"] < SW - 150]
        if not kand: continue
        schuil = r.choice(kand)
        kant = r.choice([-1, 1])
        ts = schuil["s"] * .84
        doel_d = dict(code=doel, x=schuil["x"] + kant * schuil["s"] * .36, voet=schuil["voet"] - 8, s=ts, soort="doel", flip=(kant > 0), rij=schuil["rij"])
        vrij = [d for d in dingen if d["soort"] == "boom" and d is not schuil and d["rij"] in (1, 2, 3, 4) and abs(d["x"] - schuil["x"]) > 180 and not (d["rij"] == 1 and d["x"] < 250)]
        for d, c in zip(r.sample(vrij, len(lijkt)), lijkt):
            d.update(code=c, soort="lok", s=d["s"] * .72, flip=r.random() < .5)
        dingen.append(doel_d)
        dingen.sort(key=lambda d: d["voet"])
        # zichtbaar deel van het doel: kader van het doel min de kaders van alles wat ervoor staat (ruwe schatting)
        cx, cy = doel_d["x"], doel_d["voet"] - ts / 2
        bedekt = 0.0
        for d in dingen:
            if d is doel_d or d["voet"] <= doel_d["voet"]: continue
            half = d["s"] * (.27 if d["soort"] == "boom" else .36)
            ox = max(0, min(cx + ts * .4, d["x"] + half) - max(cx - ts * .4, d["x"] - half))
            oy = max(0, min(cy + ts * .5, d["voet"]) - max(cy - ts * .5, d["voet"] - d["s"] * .95))
            bedekt += (ox * oy) / (ts * .8 * ts)
        zichtbaar = round(1 - min(1, bedekt), 2)
        if zicht[0] <= zichtbaar <= zicht[1]: break
    uit = []
    for d in dingen:
        cls = "doel" if d["soort"] == "doel" else ("dim" if opl else "")
        uit.append(emo(d["code"], d["x"], d["voet"] - d["s"] / 2, d["s"], flip=d.get("flip", False), cls=cls))
    bg = f'''<svg class="bg" viewBox="0 0 {SW} {SH}"><rect width="{SW}" height="{SH}" fill="#CFE1E6"/>
<circle cx="856" cy="62" r="40" fill="{WIT}" stroke="{INK}" stroke-width="4"/>
<path d="M0 118 C150 76 300 96 470 118 C640 140 800 84 984 104 V{SH} H0Z" fill="#E4EEF0" stroke="{INK}" stroke-width="4"/>
<path d="M0 230 C210 190 390 226 560 230 C740 234 860 196 984 212 V{SH} H0Z" fill="{WIT}" stroke="{INK}" stroke-width="4"/>
<path d="M0 470 C240 440 420 474 640 466 C800 460 900 440 984 450" fill="none" stroke="#C9D3D6" stroke-width="5" stroke-linecap="round" stroke-dasharray="2 22"/>
{sneeuw(r, 22, 8, 100)}</svg>'''
    uit.append(f'<div class="gezocht"><span>gezocht</span>{emo(doel, 83, 122, 112)}</div>')
    if opl:
        uit.append(cirkel(cx, cy, ts * .64))
    return bg + "".join(uit), dict(doel=(cx, cy, ts), zichtbaar=zichtbaar, aantal=len(dingen), lokkers=len(lijkt),
                                   uniek=sum(1 for d in dingen if d["code"] == doel) == 1, maat_op_telefoon=round(ts * 390 / 1080))


# ------------------------------------------------------------------ 2  EEN IS ANDERS
EEND = f'''<svg viewBox="0 0 100 84"><g stroke="{INK}" stroke-width="4.5" stroke-linejoin="round" stroke-linecap="round">
<path d="M8 50 C8 30 28 34 44 40 C46 20 58 8 72 10 C88 12 92 30 82 40 C92 52 86 76 60 78 H34 C16 78 8 66 8 50Z" fill="#F4C430"/>
<path d="M86 24 L98 30 L86 36 Z" fill="#E8662A"/>
<path d="M30 54 C40 62 54 62 60 52" fill="none"/></g><circle cx="74" cy="24" r="4.5" fill="{INK}"/></svg>'''


def anders(seed, kol=6, rij=7, opl=False):
    """Veld vol badeendjes; precies één zwemt de andere kant op."""
    r = random.Random(seed)
    doel = (r.randrange(0, rij), r.randrange(0, kol))
    cw, ch = SW / kol, (SH - 16) / rij
    s = min(cw * .80, ch * 1.06)
    uit = []
    for y in range(rij):
        for x in range(kol):
            is_doel = (y, x) == doel
            cx = cw * (x + .5) + r.uniform(-7, 7) + (10 if y % 2 else -10)
            cy = 8 + ch * (y + .5) + r.uniform(-4, 4)
            cls = "doel" if is_doel else ("dim" if opl else "")
            uit.append(f'<div class="eend {cls}" style="left:{cx:.0f}px;top:{cy:.0f}px;width:{s:.0f}px;transform:translate(-50%,-50%) rotate({r.uniform(-5, 5):.1f}deg) scaleX({-1 if is_doel else 1})">{EEND}</div>')
    golf = "".join(f'<path d="M-20 {y} q 30 -14 60 0 t 60 0 t 60 0 t 60 0 t 60 0 t 60 0 t 60 0 t 60 0 t 60 0 t 60 0 t 60 0 t 60 0 t 60 0 t 60 0 t 60 0 t 60 0 t 60 0" fill="none" stroke="#9CC3CE" stroke-width="4" stroke-linecap="round"/>' for y in range(56, SH, 104))
    bg = f'<svg class="bg" viewBox="0 0 {SW} {SH}"><rect width="{SW}" height="{SH}" fill="#BFDDE4"/>{golf}</svg>'
    cx = cw * (doel[1] + .5) + (10 if doel[0] % 2 else -10); cy = 8 + ch * (doel[0] + .5)
    if opl:
        uit.append(cirkel(cx, cy, s * .62, s * .56))
    return bg + "".join(uit), dict(doel=(cx, cy, s), aantal=kol * rij, uniek=True, plek=doel, maat_op_telefoon=round(s * 390 / 1080))


# ------------------------------------------------------------------ 3  VOLG DE DRAAD
def _bezier(p0, p1, p2, p3, n=28):
    pts = []
    for i in range(n + 1):
        t = i / n; u = 1 - t
        pts.append((u**3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t**3 * p3[0],
                    u**3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t**3 * p3[1]))
    return pts


def _snijpunten(a, b):
    uit = []
    for i in range(len(a) - 1):
        for j in range(len(b) - 1):
            (x1, y1), (x2, y2), (x3, y3), (x4, y4) = a[i], a[i + 1], b[j], b[j + 1]
            d = (x2 - x1) * (y4 - y3) - (y2 - y1) * (x4 - x3)
            if abs(d) < 1e-9: continue
            t = ((x3 - x1) * (y4 - y3) - (y3 - y1) * (x4 - x3)) / d
            u = ((x3 - x1) * (y2 - y1) - (y3 - y1) * (x2 - x1)) / d
            if 0 <= t < 1 and 0 <= u < 1:
                h = abs(math.degrees(math.atan2(y2 - y1, x2 - x1) - math.atan2(y4 - y3, x4 - x3))) % 180
                uit.append((x1 + t * (x2 - x1), y1 + t * (y2 - y1), min(h, 180 - h)))
    return uit


def draad(seed, opl=False, andere=("1f384", "26c4"), spook="1f98c", kr=(2, 4), ys=None, hoek=24):
    """Drie stopcontacten onder, drie dingen boven. Draden wisselen per etage van baan (vlecht).
    Welke draad loopt naar het lege plekje? Het aantal kruisingen bepaalt de moeilijkheid."""
    banen = [SW * .19, SW * .5, SW * .81]
    ys = ys or [SH - 178, 380, 206]  # etages van onder naar boven
    E = len(ys) - 1
    perms = list(itertools.permutations(range(3)))
    flips = lambda p, q: sum(1 for i, j in itertools.combinations(range(3), 2) if (p[i] - p[j]) * (q[i] - q[j]) < 0)
    for extra in range(4000):
        r = random.Random(seed * 1000 + extra)
        vol = [(0, 1, 2)]
        for _ in range(E):
            vol.append(r.choice([q for q in perms if flips(vol[-1], q) in (1, 2)]))
        tot = sum(flips(vol[k], vol[k + 1]) for k in range(E))
        if not (kr[0] <= tot <= kr[1]) or vol[-1] == (0, 1, 2): continue
        xs = [[banen[vol[k][c]] + (0 if k in (0, E) else r.uniform(-60, 60)) for c in range(3)] for k in range(E + 1)]
        paden = []
        for c in range(3):
            pad = [(xs[0][c], SH - 132), (xs[0][c], ys[0])]
            for k in range(E):
                a = (xs[k][c], ys[k]); b = (xs[k + 1][c], ys[k + 1]); h = (a[1] - b[1]) * .34
                pad += _bezier(a, (a[0], a[1] - h), (b[0], b[1] + h), b)[1:]
            paden.append(pad)
        snij = [s for i, j in itertools.combinations(range(3), 2) for s in _snijpunten(paden[i], paden[j])]
        if len(snij) != tot or min(s[2] for s in snij) < hoek: continue
        if any(math.dist(a[:2], b[:2]) < 64 for a, b in itertools.combinations(snij, 2)): continue
        break
    else:
        raise RuntimeError("geen bruikbare draden gevonden")
    doel_baan = r.randrange(3)
    antwoord = [c for c in range(3) if vol[-1][c] == doel_baan][0]
    boven = {doel_baan: "DOEL"}
    for baan, code in zip([b for b in range(3) if b != doel_baan], r.sample(list(andere), 2)):
        boven[baan] = code
    svg = [f'<svg class="bg" viewBox="0 0 {SW} {SH}"><rect width="{SW}" height="{SH}" fill="{NACHT}"/>', sneeuw(r, 70, 8, SH - 150),
           f'<path d="M0 {SH - 96} C200 {SH - 126} 420 {SH - 82} 640 {SH - 104} C800 {SH - 120} 900 {SH - 90} {SW} {SH - 102} V{SH} H0Z" fill="{WIT}" stroke="{INK}" stroke-width="4"/>',
           f'<circle cx="336" cy="62" r="34" fill="#F4E3A1" stroke="{INK}" stroke-width="4"/><circle cx="352" cy="52" r="29" fill="{NACHT}"/>']
    for c in ([c for c in range(3) if c != antwoord] + [antwoord] if opl else range(3)):
        d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in paden[c])
        kleur = ROOD if (opl and c == antwoord) else "#F2E3B3"
        op = ' opacity=".25"' if (opl and c != antwoord) else ""
        svg.append(f'<g{op}><path d="{d}" fill="none" stroke="{INK}" stroke-width="24" stroke-linecap="round" stroke-linejoin="round"/>'
                   f'<path d="{d}" fill="none" stroke="{kleur}" stroke-width="13" stroke-linecap="round" stroke-linejoin="round"/></g>')
    svg.append("</svg>")
    uit = []
    for baan in range(3):
        x = banen[baan]
        if boven[baan] == "DOEL":
            uit.append(f'<div class="leeg{" goed" if opl else ""}" style="left:{x:.0f}px;top:{ys[E] - 104:.0f}px">{emo(spook, 92, 92, 142, ink=0, style="filter:brightness(0) invert(1);opacity:.30")}<b>?</b></div>')
        else:
            uit.append(emo(boven[baan], x, ys[E] - 100, 172, cls="dim" if opl else ""))
    for c, letter in enumerate("ABC"):
        cls = "stop goed" if (opl and c == antwoord) else ("stop dim" if opl else "stop")
        uit.append(f'<div class="{cls}" style="left:{banen[c]:.0f}px;top:{SH - 84:.0f}px"><i></i><i></i><b>{letter}</b></div>')
    return "".join(svg) + "".join(uit), dict(antwoord="ABC"[antwoord], kruisingen=tot, min_hoek=round(min(s[2] for s in snij)), uniek=True,
                                             recht_boven=(doel_baan == antwoord))


# ------------------------------------------------------------------ 4  VERSCHILLEN
def _stal(dingen, hoogte, extra=""):
    bg = f'''<svg class="bg" viewBox="0 0 {SW} {hoogte}"><rect width="{SW}" height="{hoogte}" fill="#2B3F5C"/>
<path d="M0 {hoogte - 64} C220 {hoogte - 88} 480 {hoogte - 52} 700 {hoogte - 72} C840 {hoogte - 84} 920 {hoogte - 62} {SW} {hoogte - 70} V{hoogte} H0Z" fill="{WIT}" stroke="{INK}" stroke-width="4"/>
<g stroke="{INK}" stroke-width="5" stroke-linejoin="round"><path d="M250 150 L492 44 L734 150 Z" fill="#8A5A3C"/><rect x="286" y="150" width="412" height="{hoogte - 150 - 62}" fill="#E7C98F"/><rect x="286" y="150" width="26" height="{hoogte - 150 - 62}" fill="#6B4A2E"/><rect x="672" y="150" width="26" height="{hoogte - 150 - 62}" fill="#6B4A2E"/></g>
<g stroke="{INK}" stroke-width="4" stroke-linejoin="round"><path d="M430 {hoogte - 118} H554 L540 {hoogte - 70} H444 Z" fill="#8A5A3C"/><path d="M436 {hoogte - 120} q14 -18 28 -2 q14 -20 30 -2 q16 -18 30 0 q12 -14 26 4" fill="#F4C430"/></g></svg>'''
    return bg + "".join(dingen) + extra


def verschil(seed, opl=False, aantal=3):
    """Twee keer dezelfde kerststal, precies drie verschillen: iets weg, iets verwisseld, iets erbij."""
    r = random.Random(seed)
    Hh = (SH - 16) // 2
    v = Hh - 70
    basis = [("ster", "2b50", 492, 86, 84, False), ("os", "1f402", 372, v + 8, 122, True), ("ezel", "1facf", 616, v + 8, 122, False),
             ("schaap1", "1f411", 150, v + 22, 104, False), ("schaap2", "1f411", 838, v + 22, 104, True),
             ("boom1", "1f332", 62, v + 14, 150, False), ("boom2", "1f332", 928, v + 14, 150, False),
             ("engel", "1f47c", 190, 150, 84, False), ("kaars", "1f56f", 772, v + 22, 70, False), ("kind", "1f476", 492, v - 44, 60, False)]
    WISSEL = {"os": "1f404", "ezel": "1f40e", "boom1": "1f384", "boom2": "1f384", "kaars": "1f3ee"}
    wijzig = {"kind": "weg"}
    for k in r.sample(sorted(WISSEL), 1 if aantal == 3 else 2): wijzig[k] = "wissel"
    erbij = r.sample([("vogel", "1f426", 640, 100, 62, True), ("cadeau", "1f381", 232, v + 26, 64, False), ("maan", "1f319", 880, 96, 74, False)], 1 if aantal == 3 else 2)

    def teken(tweede):
        uit, plekken = [], []
        for k, c, x, voet, s, flip in basis:
            w = wijzig.get(k) if tweede else None
            if w == "weg":
                plekken.append((x, voet - s / 2 + 8, s * .95)); continue
            if w == "wissel":
                c = WISSEL[k]; plekken.append((x, voet - s / 2, s * .62))
            uit.append(emo(c, x, voet - s / 2, s, flip=flip))
        if tweede:
            for k, c, x, voet, s, flip in erbij:
                uit.append(emo(c, x, voet - s / 2, s, flip=flip)); plekken.append((x, voet - s / 2, s * .78))
        return uit, plekken
    a, _ = teken(False); b, plekken = teken(True)
    cirkels = "".join(cirkel(x, y, rr, dik=8) for x, y, rr in plekken) if opl else ""
    paneel = lambda inhoud, label: f'<div class="paneel" style="height:{Hh}px"><span class="chip">{label}</span>{inhoud}</div>'
    n = len(wijzig) + len(erbij)
    return (f'<div class="tweeluik">{paneel(_stal(a, Hh), "gisteren")}{paneel(_stal(b, Hh, cirkels), "vandaag")}</div>',
            dict(verschillen=n, uniek=n == aantal, soorten=sorted(list(wijzig.values()) + ["erbij"] * len(erbij))))


# ------------------------------------------------------------------ 5  WIE WAS HET?
KENMERK = {"hoed": ("1f3a9", 0, -.45, .64, -9), "bril": ("1f453", 0, -.04, .60, 0), "strik": ("1f380", 0, .45, .42, 0)}
KOPPEN = ["1f98a", "1f436", "1f43a", "1f431", "1f99d", "1f43b"]


def wie(seed, opl=False, dader_kop="1f43a", alle_koppen=None, zwaar=False):
    """Zes verdachten met hoed/bril/strik, drie camerabeelden (wel/niet). Precies één past,
    en elke aanwijzing is nodig: voor elke aanwijzing is er één verdachte die alleen daarop afvalt."""
    r = random.Random(seed)
    KM = dict(KENMERK, roos=("1f339", .36, .30, .36, 18)) if zwaar else KENMERK
    namen = list(KM)
    eis = {k: r.random() < .6 for k in namen}
    if all(eis.values()) or not any(eis.values()):
        k = r.choice(namen); eis[k] = not eis[k]
    dader = dict(eis)
    bijna = []
    for k in namen:
        d = dict(eis); d[k] = not d[k]; bijna.append(d)
    rest = [dict(zip(namen, c)) for c in itertools.product([True, False], repeat=len(namen))]
    rest = [d for d in rest if d != dader and d not in bijna]
    r.shuffle(rest)
    N = 8 if zwaar else 6
    verd = [dader] + bijna + rest[:N - 1 - len(bijna)]
    pool = [k for k in (alle_koppen or (KOPPEN + ["1f430", "1f42d", "1f437"] if zwaar else KOPPEN)) if k != dader_kop]
    koppen = [dader_kop] + r.sample(pool, N - 1)
    volg = list(range(N)); r.shuffle(volg)
    past = [i for i, vi in enumerate(volg) if all(verd[vi][k] == eis[k] for k in namen)]
    nodig = all(sum(1 for d in verd if all(d[j] == eis[j] for j in namen if j != k)) > 1 for k in namen)
    kaarten = []
    for plek, vi in enumerate(volg):
        d = verd[vi]; s = 132 if zwaar else 164; cx, cy = (114, 150) if zwaar else (150, 146)
        lagen = [emo(koppen[vi], cx, cy, s)]
        for k in ("strik", "bril", "hoed", "roos"):
            if d.get(k):
                c, dx, dy, f, rot = KM[k]
                lagen.append(emo(c, cx + dx * s, cy + dy * s, s * f, rot=rot))
        goed = plek in past
        cls = "kaart" + ((" goed" if goed else " fout") if opl else "")
        kaarten.append(f'<div class="{cls}"><div class="strepen"></div>{"".join(lagen)}<b class="letter">{"ABCDEFGH"[plek]}</b></div>')
    tegels = "".join(f'<div class="tegel {"wel" if eis[k] else "niet"}">{emo(KM[k][0], 62, 62, 86)}<b>{"✓" if eis[k] else "✕"}</b></div>' for k in namen)
    htmlx = f'<div class="wie{" zwaar" if zwaar else ""}"><div class="camera"><span>De deurbel zag:</span>{tegels}</div><div class="rijtje">{"".join(kaarten)}</div></div>'
    zin = ", ".join(("wel " if eis[k] else "geen ") + k for k in namen)
    return htmlx, dict(antwoord="ABCDEFGH"[past[0]] if len(past) == 1 else None, uniek=len(past) == 1, elke_aanwijzing_nodig=nodig, zin=zin)


# ------------------------------------------------------------------ 6  KRAAK DE CODE
SYMBOLEN = ["1f384", "2b50", "1f514", "2744", "1f381", "1f56f", "1f36a", "1f98c", "26c4", "1f9e6"]


def code(seed, woord="BUUR", afleiders="OMAKS", opl=False):
    """Een woord in symbolen met een sleutel eronder. Elk symbool staat voor precies één letter."""
    r = random.Random(seed)
    letters = (list(dict.fromkeys(woord)) + [c for c in afleiders if c not in woord])[:8]
    sym = r.sample(SYMBOLEN, len(letters))
    sleutel = dict(zip(letters, sym))
    volg = letters[:]; r.shuffle(volg)
    vak = lambda inhoud, cls="": f'<div class="vak {cls}">{inhoud}</div>'
    boven = "".join(vak(f'<b>{c}</b>' if opl else emo(sleutel[c], 75, 75, 104)) for c in woord)
    onder = "".join(f'<div class="sl {"aan" if (opl and c in woord) else ""}">{emo(sleutel[c], 44, 44, 62)}<i>=</i><b>{c}</b></div>' for c in volg)
    htmlx = f'''<div class="codeveld"><div class="kaartje"><div class="zegel">{emo("1f54a", 46, 48, 60)}</div>
<p class="groet">Fijne dagen!</p><p class="van">groetjes van</p><div class="woord" style="transform:scale({min(1, 770 / (len(woord) * 166)):.2f});transform-origin:top center">{boven}</div></div>
<div class="sleutel"><span>sleutel</span><div class="sls">{onder}</div></div></div>'''
    terug = {v: k for k, v in sleutel.items()}
    return htmlx, dict(antwoord=woord, uniek=len(set(sym)) == len(sym) and "".join(terug[sleutel[c]] for c in woord) == woord, symbolen=len(sym))


# ------------------------------------------------------------------ 7  ECHT OF VERZONNEN?
def koppen3(seed, echt, nep, opl=False):
    """Drie krantenknipsels, één is verzonnen."""
    r = random.Random(seed)
    alle = [(c, k, True) for c, k in echt] + [(nep[0], nep[1], False)]
    r.shuffle(alle)
    uit = []
    for i, (c, k, waar) in enumerate(alle):
        cls = "knipsel" + ((" echt" if waar else " nep") if opl else "")
        stempel = f'<em>{"echt gebeurd" if waar else "verzonnen"}</em>' if opl else ""
        uit.append(f'<div class="{cls}" style="transform:rotate({[-2.2, 1.6, -1.2][i]}deg)"><b class="letter">{"ABC"[i]}</b>{emo(c, 96, 96, 132)}<p>{e(k)}</p>{stempel}</div>')
    antwoord = "ABC"[[w for _, _, w in alle].index(False)]
    return f'<div class="knipsels">{"".join(uit)}</div>', dict(antwoord=antwoord, uniek=sum(1 for _, _, w in alle if not w) == 1)


# ------------------------------------------------------------------ 8  OOGGETUIGE
VOERTUIG = {"1f6f4": "Op de step.", "1f6b2": "Op de fiets.", "1f6d2": "Met de winkelwagen.", "1f6f7": "Op de slee."}
KIJKER = {"1f408": "De kat.", "1f415": "De hond.", "1f407": "Het konijn.", "1f989": "De uil."}
HOOFD = {"1f9e2": "Een pet.", "1f3a9": "Een hoge hoed.", "1f451": "Een kroon."}
VRAGEN = [("voertuig", "Waarop reed de dief weg?", VOERTUIG), ("kijker", "Welk dier keek toe?", KIJKER), ("hoofd", "Wat had de dief op?", HOOFD)]


def getuige(seed, fase="kijk", buit="1f385", dief="1f99d"):
    """Bewakingsbeeld om te onthouden; daarna één vraag met drie plaatjes. fase: kijk | vraag | opl."""
    r = random.Random(seed)
    wat = dict(voertuig=r.choice(list(VOERTUIG)), kijker=r.choice(list(KIJKER)), hoofd=r.choice(list(HOOFD)))
    soort, vraag, tabel = VRAGEN[r.randrange(3)]
    goed = wat[soort]
    opties = [goed] + r.sample([c for c in tabel if c != goed], 2); r.shuffle(opties)
    antwoord = "ABC"[opties.index(goed)]
    info = dict(antwoord=antwoord, vraag=vraag, zin=tabel[goed], uniek=opties.count(goed) == 1 and all(o == goed or o not in wat.values() for o in opties), soort=soort)
    if fase == "vraag":
        kaarten = "".join(f'<div class="optie"><b class="letter">{"ABC"[i]}</b>{emo(c, 140, 150, 190)}</div>' for i, c in enumerate(opties))
        return f'<div class="opties">{kaarten}</div>', info
    plek = dict(voertuig=(430, 560, 250), dief=(452, 420, 150), hoofd=(452, 338, 92), buit=(742, 250, 236), kijker=(858, 628, 140))
    lagen = [f'<svg class="bg" viewBox="0 0 {SW} {SH}"><rect width="{SW}" height="{SH}" fill="#2B3F5C"/>{sneeuw(r, 40, 8, 420)}'
             f'<path d="M0 {SH - 110} C240 {SH - 136} 520 {SH - 96} 760 {SH - 118} C880 {SH - 128} 940 {SH - 108} {SW} {SH - 114} V{SH} H0Z" fill="{WIT}" stroke="{INK}" stroke-width="4"/>'
             f'<path d="M500 420 C580 380 640 330 700 300" fill="none" stroke="{WIT}" stroke-width="5" stroke-dasharray="4 12" stroke-linecap="round"/></svg>',
             emo("1f3e0", 150, 500, 250), emo("1f332", 300, 520, 170),
             emo(wat["voertuig"], *plek["voertuig"]), emo(dief, *plek["dief"]), emo(wat["hoofd"], *plek["hoofd"], rot=-10),
             emo(buit, *plek["buit"], rot=14), emo(wat["kijker"], *plek["kijker"], flip=True),
             '<div class="cam"><i></i>REC</div><div class="hoek h1"></div><div class="hoek h2"></div><div class="hoek h3"></div><div class="hoek h4"></div>']
    if fase == "opl":
        x, y, s = plek[soort]
        lagen.append(cirkel(x, y, s * .62))
    return "".join(lagen), info


# ------------------------------------------------------------------ 9  SCHADUWSPEL
FIGUUR = {"1f996": dict(kruin=(-.191, -.48), staart=(.47, .30))}  # gemeten in de tekening


def schaduw(seed, opl=False, doel="1f996", ander="1f998"):
    """Eén dier in kleur, vier schaduwen: de echte, één met een hoed, één zonder staartpunt, één ander dier.
    Niets is gespiegeld, zodat er maar één schaduw precies past."""
    r = random.Random(seed)
    m = FIGUUR[doel]
    opties = [(doel, None), (doel, "hoed"), (doel, "staart"), (ander, None)]
    r.shuffle(opties)
    goed = [i for i, (c, w) in enumerate(opties) if c == doel and w is None]
    kaarten = []
    S, CX, CY = 170, 112, 138
    for i, (c, w) in enumerate(opties):
        cls = "schim" + ((" goed" if i in goed else " fout") if opl else "")
        lagen = emo(c, CX, CY, S, ink=0, style="filter:brightness(0);")
        if w == "hoed":
            lagen += emo("1f3a9", CX + m["kruin"][0] * S + 4, CY + m["kruin"][1] * S - 14, 72, rot=-8, ink=0, style="filter:brightness(0);")
        if w == "staart":
            lagen += f'<i class="hap" style="left:{CX + m["staart"][0] * S:.0f}px;top:{CY + m["staart"][1] * S:.0f}px"></i>'
        kaarten.append(f'<div class="{cls}"><div class="binnen">{lagen}</div><b class="letter">{"ABCD"[i]}</b></div>')
    bg = f'''<svg class="bg" viewBox="0 0 {SW} {SH}"><rect width="{SW}" height="{SH}" fill="#E9B44C"/>
<circle cx="800" cy="120" r="70" fill="#F7E3A6" stroke="{INK}" stroke-width="4"/>
<path d="M0 330 C200 300 420 344 640 322 C800 306 900 330 {SW} 318 V{SH} H0Z" fill="#B9A27A" stroke="{INK}" stroke-width="4"/>
<path d="M0 392 H{SW}" stroke="{WIT}" stroke-width="8" stroke-dasharray="46 34"/></svg>'''
    htmlx = bg + emo("26fd", 150, 220, 200) + emo(doel, 470, 232, 290) + f'<div class="schimmen">{"".join(kaarten)}</div>'
    return htmlx, dict(antwoord="ABCD"[goed[0]] if len(goed) == 1 else None, uniek=len(goed) == 1 and len(set(opties)) == 4)


# ------------------------------------------------------------------ vaste vorm
CSS = f"""
@font-face{{font-family:Abril;src:url('file://{FONTS}/AbrilFatface-Regular.ttf')}}
@font-face{{font-family:Plex;src:url('file://{FONTS}/IBMPlexMono-Regular.ttf');font-weight:400}}
@font-face{{font-family:Plex;src:url('file://{FONTS}/IBMPlexMono-SemiBold.ttf');font-weight:600 700}}
@font-face{{font-family:Serif4;src:url('file://{FONTS}/SourceSerif4-VF.ttf');font-weight:200 900}}
@font-face{{font-family:Serif4;src:url('file://{FONTS}/SourceSerif4-Italic-VF.ttf');font-style:italic;font-weight:200 900}}
*{{box-sizing:border-box}}body{{margin:0}}
.pag{{width:1080px;height:1350px;padding:34px 42px 26px;background:{PAPIER};color:{INK};font-family:Serif4,Georgia,serif;display:flex;flex-direction:column;overflow:hidden;position:relative}}
.strip{{display:flex;justify-content:space-between;align-items:center;font-family:Plex;font-weight:600;font-size:30px;letter-spacing:.06em;text-transform:uppercase;height:48px;white-space:nowrap}}
.strip .st{{border:4px solid {ROOD};color:{ROOD};padding:1px 14px 0;border-radius:8px;transform:rotate(-2deg)}}
.strip .st i{{font-style:normal;letter-spacing:.12em;margin-left:12px}}
.mast{{margin-top:10px;border-top:7px solid {INK};border-bottom:4px double {INK};padding:6px 0 10px;text-align:center;font-style:italic;font-size:40px;line-height:1.1;white-space:nowrap}}
.mast b{{font-family:Abril;font-style:normal;font-weight:400;font-size:62px;margin-left:10px}}
.kop{{margin:16px 0 14px;font-family:Abril;font-weight:400;font-size:92px;line-height:.98;text-align:center;white-space:nowrap}}
.kop.klein{{font-size:78px;margin:22px 0 18px}}
.veld{{position:relative;border:6px solid {INK};background:{WIT};width:{SW + 12}px;height:{SH + 62 + 12}px;display:flex;flex-direction:column;flex:none}}
.vraag{{background:{INK};color:{WIT};height:62px;display:flex;align-items:center;justify-content:center;font-weight:700;font-size:44px;line-height:1;flex:none;white-space:nowrap}}
.vraag.rood{{background:{ROOD}}}
.scene{{position:relative;width:{SW}px;height:{SH}px;overflow:hidden;flex:none}}
.bg{{position:absolute;inset:0;width:100%;height:100%}}
.e{{position:absolute;display:block}}
.dim{{opacity:.28}}
.grijs .scene{{filter:grayscale(1) contrast(1.08)}}
.cirkel{{position:absolute;overflow:visible;z-index:5}}
.voet{{flex:1;display:flex;align-items:center;gap:10px;min-height:0;margin-top:6px}}
.voet .duif{{width:170px;flex:none;margin-left:-8px}}.voet .duif svg{{display:block;width:100%}}
.ballon{{position:relative;background:{WIT};border:5px solid {INK};border-radius:26px;padding:12px 24px 14px;font-size:42px;font-weight:600;line-height:1.08;max-width:520px}}
.ballon:before{{content:"";position:absolute;left:-23px;top:50%;margin-top:-14px;border:14px solid transparent;border-right:22px solid {INK};border-left:0}}
.ballon:after{{content:"";position:absolute;left:-14px;top:50%;margin-top:-9px;border:9px solid transparent;border-right:15px solid {WIT};border-left:0}}
.veeg{{margin-left:auto;display:flex;align-items:center;gap:12px;font-family:Plex;font-weight:600;font-size:32px;letter-spacing:.05em;text-transform:uppercase;white-space:nowrap}}
.veeg b{{display:inline-flex;align-items:center;justify-content:center;width:76px;height:76px;border-radius:50%;background:{ROOD};color:{WIT};font-size:46px;font-family:Serif4}}
.eend{{position:absolute}}.eend svg{{display:block;width:100%}}
.stop{{position:absolute;width:108px;height:108px;margin-left:-54px;margin-top:-54px;background:{WIT};border:6px solid {INK};border-radius:22px;display:flex;align-items:center;justify-content:center;gap:16px}}
.stop i{{width:14px;height:28px;background:{INK};border-radius:6px;margin-top:-34px}}
.stop b{{position:absolute;bottom:0;left:0;right:0;text-align:center;font-family:Abril;font-weight:400;font-size:50px;line-height:1.05}}
.stop.goed{{background:{ROOD};color:{WIT}}}.stop.goed i{{background:{WIT}}}
.leeg{{position:absolute;width:184px;height:184px;margin-left:-92px;margin-top:-92px;border:6px dashed {WIT};border-radius:50%}}
.leeg b{{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;font-family:Abril;font-weight:400;font-size:104px;color:{WIT}}}
.leeg.goed{{border-color:{ROOD};border-style:solid;border-width:10px;background:rgba(200,16,46,.25)}}
.tweeluik{{display:flex;flex-direction:column;gap:16px;height:100%;background:{INK}}}
.paneel{{position:relative;overflow:hidden}}
.chip{{position:absolute;left:14px;top:12px;z-index:6;background:{WIT};border:4px solid {INK};padding:0 12px;font-family:Plex;font-weight:600;font-size:30px;letter-spacing:.06em;text-transform:uppercase}}
.wie{{height:100%;background:#E3D2AE;display:flex;flex-direction:column;align-items:center;gap:12px;padding:12px 0 0}}
.camera{{display:flex;align-items:center;gap:20px;background:{INK};color:{WIT};border-radius:20px;padding:8px 26px;height:142px}}
.camera span{{font-family:Plex;font-weight:600;font-size:34px;letter-spacing:.04em;text-transform:uppercase;margin-right:6px}}
.tegel{{position:relative;width:124px;height:124px;background:{WIT};border-radius:16px}}
.tegel b{{position:absolute;right:-16px;bottom:-10px;width:58px;height:58px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-family:Plex;font-size:40px;color:#fff;border:4px solid {INK}}}
.tegel.wel b{{background:#2E8B57}}.tegel.niet b{{background:{ROOD}}}
.rijtje{{display:grid;grid-template-columns:repeat(3,300px);gap:12px 22px}}
.kaart{{position:relative;width:300px;height:276px;background:{WIT};border:5px solid {INK};overflow:hidden}}
.strepen{{position:absolute;inset:0;background:repeating-linear-gradient(to bottom,transparent 0 42px,#DDD6C8 42px 46px)}}
.letter{{position:absolute;left:8px;top:8px;width:62px;height:62px;border-radius:50%;background:{INK};color:{WIT};display:flex;align-items:center;justify-content:center;font-family:Abril;font-weight:400;font-size:42px;z-index:4}}
.wie.zwaar .rijtje{{grid-template-columns:repeat(4,228px);gap:12px 14px}}.wie.zwaar .kaart{{width:228px}}.wie.zwaar .camera span{{font-size:30px}}
.kaart.fout>*{{opacity:.3}}.kaart.goed{{border-color:{ROOD};border-width:11px}}.kaart.goed .letter{{background:{ROOD}}}
.codeveld{{height:100%;background:#2F5D50;display:flex;flex-direction:column;align-items:center;justify-content:space-between;padding:22px 0 18px}}
.kaartje{{position:relative;width:820px;height:430px;background:{WIT};border:6px solid {INK};transform:rotate(-1.5deg);display:flex;flex-direction:column;align-items:center;padding-top:22px;box-shadow:14px 14px 0 rgba(0,0,0,.28)}}
.zegel{{position:absolute;right:22px;top:20px;width:96px;height:104px;border:4px dashed {INK};background:#F3D9D9}}
.groet{{margin:0;font-family:Abril;font-size:74px;line-height:1}}.van{{margin:14px 0 14px;font-style:italic;font-size:42px;line-height:1}}
.woord{{display:flex;gap:16px}}
.vak{{position:relative;width:150px;height:150px;border:5px solid {INK};background:{PAPIER};border-radius:14px}}
.vak b{{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;font-family:Abril;font-weight:400;font-size:112px;color:{ROOD}}}
.sleutel{{width:920px;background:{INK};border-radius:20px;padding:8px 18px 16px;color:{WIT}}}
.sleutel span{{display:block;text-align:center;font-family:Plex;font-weight:600;font-size:30px;letter-spacing:.1em;text-transform:uppercase;margin-bottom:6px}}
.sls{{display:grid;grid-template-columns:repeat(4,1fr);gap:10px}}
.sl{{position:relative;height:86px;background:{WIT};color:{INK};border-radius:12px;display:flex;align-items:center;justify-content:flex-end;padding-right:16px;gap:10px}}
.sl .e{{left:46px!important}}.sl i{{font-style:normal;font-size:40px;font-weight:700}}.sl b{{font-family:Abril;font-weight:400;font-size:60px;line-height:1;width:54px;text-align:center}}
.sl.aan{{outline:7px solid {ROOD}}}
.knipsels{{height:100%;background:#D8C7A3;display:flex;flex-direction:column;justify-content:center;align-items:center;gap:20px}}
.knipsel{{position:relative;width:890px;height:214px;background:{WIT};border:5px solid {INK};box-shadow:10px 10px 0 rgba(0,0,0,.22);display:flex;align-items:center;padding-left:296px;padding-right:20px}}
.knipsel .e{{left:196px!important;top:104px!important}}
.knipsel p{{margin:0;font-family:Abril;font-size:54px;line-height:1.04}}
.knipsel .letter{{left:22px;top:50%;margin-top:-40px;width:80px;height:80px;font-size:54px}}
.knipsel em{{position:absolute;right:18px;top:-26px;z-index:6;font-family:Plex;font-style:normal;font-weight:600;font-size:32px;letter-spacing:.06em;text-transform:uppercase;border:5px solid;padding:0 12px;border-radius:8px;transform:rotate(-4deg);background:{WIT}}}
.knipsel.echt em{{color:#2E8B57}}.knipsel.nep em{{color:{ROOD}}}.knipsel.nep{{border-color:{ROOD};border-width:10px}}.knipsel.echt>p,.knipsel.echt>.e{{opacity:.45}}
.cam{{position:absolute;left:34px;top:26px;font-family:Plex;font-weight:600;font-size:34px;letter-spacing:.1em;color:{WIT};display:flex;align-items:center;gap:12px}}
.cam i{{width:24px;height:24px;border-radius:50%;background:{ROOD}}}
.hoek{{position:absolute;width:64px;height:64px;border:7px solid {WIT}}}
.h1{{left:16px;top:16px;border-right:0;border-bottom:0}}.h2{{right:16px;top:16px;border-left:0;border-bottom:0}}.h3{{left:16px;bottom:16px;border-right:0;border-top:0;border-color:{INK}}}.h4{{right:16px;bottom:16px;border-left:0;border-top:0;border-color:{INK}}}
.opties{{height:100%;background:#2B3F5C;display:flex;align-items:center;justify-content:center;gap:26px}}
.optie{{position:relative;width:286px;height:320px;background:{WIT};border:6px solid {INK};border-radius:18px;box-shadow:10px 10px 0 rgba(0,0,0,.3)}}
.optie .letter{{left:50%;margin-left:-40px;top:auto;bottom:-44px;width:80px;height:80px;font-size:54px}}
.schimmen{{position:absolute;left:0;right:0;bottom:22px;display:flex;justify-content:center;gap:16px}}
.schimmen{{bottom:44px!important}}
.schim{{position:relative;width:224px;height:260px;background:{WIT};border:6px solid {INK};border-radius:16px}}
.schim .binnen{{position:absolute;inset:0;overflow:hidden;border-radius:10px}}
.schim .letter{{left:50%;margin-left:-31px;top:auto;bottom:-36px}}
.hap{{position:absolute;width:76px;height:76px;margin:-38px 0 0 -38px;border-radius:50%;background:{WIT}}}
.gezocht{{position:absolute;left:18px;top:14px;width:176px;height:196px;background:{WIT};border:5px solid {INK};transform:rotate(-4deg);box-shadow:8px 8px 0 rgba(0,0,0,.22);z-index:4}}
.gezocht span{{display:block;text-align:center;font-family:Plex;font-weight:600;font-size:30px;letter-spacing:.03em;text-transform:uppercase;color:{ROOD};line-height:1.5}}
.schim.fout>*{{opacity:.3}}.schim.goed{{border-color:{ROOD};border-width:11px}}.schim.goed .letter{{background:{ROOD}}}
.echt3{{flex:1;display:flex;flex-direction:column;justify-content:space-between;padding-top:20px;min-height:0}}
.groot{{font-family:Abril;font-size:124px;line-height:.95;margin:0;white-space:nowrap}}
.plaatsje{{font-size:50px;line-height:1.15;margin:18px 0 0}}.plaatsje s{{color:#777}}.plaatsje b{{color:{ROOD};font-weight:800}}
.rijn{{display:flex;align-items:center;gap:20px;margin-top:26px}}
.nieuws{{font-size:56px;line-height:1.18;font-weight:500;margin:0;flex:1}}
.held{{position:relative;width:300px;height:300px;flex:none}}.held svg{{width:100%;transform:rotate(-6deg)}}
.bron{{font-family:Plex;font-size:30px;letter-spacing:.03em;margin:24px 0 0}}
.week{{border-top:4px double {INK};padding-top:16px}}
.week p{{margin:0 0 12px;font-family:Plex;font-weight:600;font-size:30px;letter-spacing:.07em;text-transform:uppercase}}
.vakjes{{display:flex;gap:12px}}.vakjes div{{flex:1;height:136px;border:5px solid {INK};background:{WIT};display:flex;flex-direction:column;align-items:center;justify-content:center;font-family:Abril;font-size:76px;line-height:1}}
.vakjes div small{{font-family:Plex;font-weight:600;font-size:30px;letter-spacing:.06em;text-transform:uppercase;margin-bottom:2px}}
.vakjes .nu{{background:{ROOD};color:{WIT}}}.vakjes .nog{{color:#B9B2A6}}
.volg{{display:flex;align-items:center;gap:18px;background:{INK};color:{WIT};border-radius:28px;padding:14px 26px;margin-top:20px}}
.volg .duif{{width:124px;flex:none}}.volg .duif svg{{display:block;width:100%}}
.volg p{{margin:0;font-size:48px;font-weight:700;line-height:1.1}}.volg p span{{display:block;font-family:Plex;font-weight:600;font-size:32px;letter-spacing:.03em;margin-top:8px;color:#F4C430}}
.lijst{{margin:22px 0 0;padding:0;list-style:none;font-size:44px;line-height:1.36}}.lijst b{{font-family:Plex;font-weight:600;font-size:32px;text-transform:uppercase;letter-spacing:.06em;display:inline-block;width:76px;color:{ROOD}}}
.cvvak{{height:204px;margin-top:8px;display:flex;align-items:center;justify-content:center;flex:none}}
.cvkop{{margin:0;width:100%;font-family:Abril;font-weight:400;font-size:104px;line-height:.98;text-align:center;text-wrap:balance}}
.cvmid{{display:flex;justify-content:center;margin:12px 0 12px;flex:none}}
.cvpil{{display:inline-flex;align-items:center;gap:14px;height:58px;background:{ROOD};color:{WIT};font-family:Plex;font-weight:600;font-size:36px;letter-spacing:.04em;text-transform:uppercase;padding:0 22px 0 16px;border-radius:12px;white-space:nowrap}}
.veld.cvveld{{height:{SH + 12}px}}
.voet.cvvoet{{align-items:flex-start;margin-top:0;padding-top:12px}}.voet.cvvoet .duif{{width:156px}}
.cvnaast{{flex:1;min-width:0;display:flex;flex-direction:column;gap:12px;padding-top:14px}}
.cvrij{{display:flex;align-items:center}}.cvrij .ballon{{max-width:560px}}
.cvonder{{display:flex;justify-content:space-between;align-items:baseline;padding-left:6px;font-style:italic;font-size:32px;white-space:nowrap}}
.cvonder b{{font-family:Abril;font-style:normal;font-weight:400}}.cvonder span{{font-family:Plex;font-style:normal;font-weight:600;font-size:30px;letter-spacing:.03em}}
.stuur{{margin:0;border:5px solid {INK};background:{WIT};border-radius:28px;padding:14px 26px;font-size:44px;font-weight:700;line-height:1.1;text-align:center;text-wrap:balance}}
"""
STERK = {1: "●○○", 2: "●●○", 3: "●●●"}
STERKNAAM = {1: "makkelijk", 2: "gemiddeld", 3: "pittig"}

# ------------------------------------------------------------------ proeven voor meer bereik (schakelaars.json in de repo-root)
SCHAKELAARS = pathlib.Path(__file__).resolve().parents[4] / "schakelaars.json"
# Zoveel tellen krijgt de lezer op de cover en in de Reel. Tot en met 20 kan de soort ook een Reel worden;
# de soorten met een minuut zijn te veel lezen of rekenen voor een filmpje.
TELLEN = {
    "Zoek 'm": 15, "Eén is anders": 15, "Verschillen": 20, "Ooggetuige": 10, "Schaduwspel": 15, "Welk stukje past?": 15, "Tel mee": 20,
    "Wie was het?": 20, "Wie woont waar?": 60, "Sudoku": 60, "Wie liegt?": 60, "Verstopveld": 60,
    "Doolhof": 15, "Volg de draad": 15, "Kaats de straal": 15, "Spring mee": 20,
    "Reken mee": 60, "Weegschaal": 20, "Lucifers": 15,
    "Kraak de code": 60, "Beeldcode": 60, "Rebus": 15, "Woordzoeker": 60,
    "Kubus": 15, "Gedraaid": 15, "Onderop": 15, "Patroon": 15, "Echt of nep?": 15,
}
# Het woord waarop mensen zo'n puzzel zoeken: vooraan in het bijschrift, als hashtag en in de alt-tekst.
ZOEKWOORD = {
    "Zoek 'm": "zoekplaatje", "Eén is anders": "zoekplaatje", "Verschillen": "zoek de verschillen", "Ooggetuige": "geheugentest",
    "Schaduwspel": "schaduwpuzzel", "Welk stukje past?": "puzzelstukje", "Tel mee": "telpuzzel",
    "Wie was het?": "wie is de dader", "Wie woont waar?": "logikwis", "Sudoku": "sudoku", "Wie liegt?": "logisch raadsel", "Verstopveld": "logische puzzel",
    "Doolhof": "doolhof", "Volg de draad": "volg de lijn", "Kaats de straal": "spiegelpuzzel", "Spring mee": "logische puzzel",
    "Reken mee": "rekenraadsel", "Weegschaal": "rekenraadsel", "Lucifers": "luciferpuzzel",
    "Kraak de code": "geheimschrift", "Beeldcode": "geheimschrift", "Rebus": "rebus", "Woordzoeker": "woordzoeker",
    "Kubus": "ruimtelijk inzicht", "Gedraaid": "ruimtelijk inzicht", "Onderop": "ruimtelijk inzicht", "Patroon": "patroonpuzzel", "Echt of nep?": "echt of nep",
}
KLOK = (f'<svg viewBox="0 0 40 44" width="40" height="44"><rect x="15" y="0" width="10" height="6" rx="2" fill="{WIT}"/>'
        f'<circle cx="20" cy="25" r="16" fill="none" stroke="{WIT}" stroke-width="5"/>'
        f'<path d="M20 25 V14 M20 25 L28 29" stroke="{WIT}" stroke-width="5" stroke-linecap="round" fill="none"/></svg>')
# Kiest de grootste letter waarbij de vraag in twee regels in het kopvak past (drie regels als het echt niet anders kan).
# De ballon: past de tekst met een iets kleinere letter op één regel, dan zo; anders hooguit twee regels.
PASKOP = """<script>document.fonts.ready.then(() => { const k = document.getElementById('cvkop'); if (!k) return; const vak = k.parentElement;
const past = n => Math.round(k.clientHeight / parseFloat(getComputedStyle(k).lineHeight)) <= n && k.scrollWidth <= k.clientWidth + 1 && k.clientHeight <= vak.clientHeight;
const kies = () => { for (let s = 108; s >= 60; s -= 2) { k.style.fontSize = s + 'px'; if (past(2)) return; }
  for (let s = 62; s >= 50; s -= 2) { k.style.fontSize = s + 'px'; if (past(3)) return; } }; kies();
const b = document.querySelector('.cvrij .ballon'); if (!b) return;
const regels = f => { b.style.fontSize = f + 'px'; return Math.round((b.clientHeight - 26) / (f * 1.08)); };
let f = 42; if (regels(42) === 2) { for (f = 40; f >= 36 && regels(f) > 1; f -= 2); if (f < 36) f = 42; }
while (regels(f) > 2 && f > 32) f -= 2; })</script>"""


def schakelaars():
    """Welke schakelaars aan staan. Alleen 'true' in schakelaars.json telt; ontbreekt het bestand of de regel, dan is het uit
    en blijft alles zoals het was. DUIF_PROEF is alleen voor scripts/proefdruk.py (een proefdruk buiten de repo), nooit voor een taak."""
    try: aan = {k for k, v in json.load(open(SCHAKELAARS, encoding="utf-8")).items() if v is True}
    except (OSError, ValueError, AttributeError): aan = set()
    return aan | {k.strip() for k in os.environ.get("DUIF_PROEF", "").split(",") if k.strip()}


def tellen_van(z):
    return z.get("tellen") or TELLEN.get(z.get("techniek"), 15)


def tijd(n, vraag=False):
    """15 -> 'in 15 seconden' (voor de vraag op de cover) of 'in 15 tellen'; een minuut heet een minuut."""
    return "binnen een minuut" if n >= 60 else f"in {n} seconden" if vraag else f"in {n} tellen"


def zaaknummer(z):
    m = re.match(r"\d+", str(z["nr"]))
    return int(m.group()) if m else z["nr"]


def zoekregel(techniek, vraag, n):
    """De eerste regel van het bijschrift: eerst de woorden waarop mensen zoeken, dan de vraag en de tijd.
    Bij Ooggetuige staat de vraag er niet in: wie hem vooraf leest, weet waar hij op moet letten en dan is de geheugentest weg."""
    zoek = ZOEKWOORD.get(techniek, "puzzel")
    if techniek == "Ooggetuige": return f"Dagpuzzel ({zoek}): Onthoud dit beeld in 5 tellen. Weet jij daarna het antwoord?"
    return f"Dagpuzzel ({zoek}): {vraag} Lukt het jou {tijd(n, vraag=True)}?"


def hashtags(techniek):
    zoek = "#" + re.sub(r"[^a-z]", "", ZOEKWOORD.get(techniek, "puzzel").lower())
    return " ".join(dict.fromkeys(["#dagpuzzel", "#puzzel", "#breinbreker", zoek, "#raadsel"]))


def alt_teksten(z, info, dias):
    """Alt-tekst per dia, voor wie de plaatjes niet kan zien: de vraag, het antwoord en wat er echt gebeurd is.
    z mag een zin 'alt' hebben die de tekening van dia 1 beschrijft. Geeft {bestandsnaam: tekst}, elk hooguit 1000 tekens."""
    zoek = ZOEKWOORD.get(z["techniek"], "puzzel"); beeld = (z.get("alt") or "").strip(); antw = info.get("antwoord")
    vraag = z.get("vraag") or info.get("vraag", "")
    vraag2 = z.get("vraag2") or (f"{antw}: {info['zin']}" if z.get("soort") == "getuige" else f"Het was {antw}." if antw else "Opgelost.")
    echt = (f"Echt gebeurd. {z['plaats']} heet in het echt {z.get('echt_plaats', '')}. {z.get('nieuws', '')} Bron: {z.get('bron', '')}."
            if z.get("echt_plaats") else "Echt gebeurd: het nieuws achter deze puzzel.")
    uit = {}
    for naam in dias:
        if "-kijk" in naam: t = f"Geheugentest van Detective Duif. Een bewakingsbeeld om vijf tellen te bekijken. {beeld}"
        elif "-vraag" in naam: t = f"De vraag bij het bewakingsbeeld: {vraag} Kies uit A, B of C."
        elif "-zaak" in naam: t = f"Dagpuzzel van Detective Duif, een {zoek}. De vraag: {vraag} {beeld} De duif zegt: {z.get('ballon', '')}"
        elif "-opgelost" in naam: t = f"De oplossing van de puzzel. {vraag2}"
        elif "-echt" in naam: t = echt
        else: t = f"Dia van de dagpuzzel van Detective Duif, De Krant van {z['plaats']}."
        uit[naam] = re.sub(r"\s+", " ", t).strip()[:1000]
    return uit


def kopregels(z, stempel=None):
    st = stempel or f"{e(z['techniek'])}<i>{STERK[z['sterk']]}</i>"
    return (f'<div class="strip"><span>Detective Duif · zaak {z["nr"]}</span><span class="st">{st}</span></div>'
            f'<div class="mast">De Krant van<b>{e(z["plaats"])}</b></div>')


def pagina(z, kop, veld_html, vraag, ballon, stemming, veeg, rood=False, extra=""):
    return f"""<div class="pag {extra}">{kopregels(z)}<h1 class="{'kop klein' if len(kop) > 17 else 'kop'}">{e(kop)}</h1>
<div class="veld"><div class="vraag{' rood' if rood else ''}">{e(vraag)}</div><div class="scene">{veld_html}</div></div>
<div class="voet"><div class="duif">{duif_svg(stemming)}</div><div class="ballon">{e(ballon)}</div><div class="veeg">{e(veeg)}<b>→</b></div></div></div>"""


def pagina_vraag(z, kop, veld_html, pil, ballon, stemming, veeg):
    """Cover met de vraag als kop (schakelaar cover_vraag): je ziet meteen wat je moet doen, ook in het raster van het profiel.
    De naam van de krant staat klein onderaan; dia 2 en 3 houden de krantenkop."""
    return f"""<div class="pag"><div class="strip"><span>Detective Duif · dagpuzzel #{zaaknummer(z)}</span><span class="st">{STERKNAAM[z['sterk']]}<i>{STERK[z['sterk']]}</i></span></div>
<div class="cvvak"><h1 class="cvkop" id="cvkop">{e(kop)}</h1></div>
<div class="cvmid"><span class="cvpil">{KLOK}{e(pil)}</span></div>
<div class="veld cvveld"><div class="scene">{veld_html}</div></div>
<div class="voet cvvoet"><div class="duif">{duif_svg(stemming)}</div><div class="cvnaast"><div class="cvrij"><div class="ballon">{e(ballon)}</div><div class="veeg">{e(veeg)}<b>→</b></div></div>
<div class="cvonder"><i>De Krant van <b>{e(z['plaats'])}</b></i><span>@detectiveduif</span></div></div></div></div>{PASKOP}"""


def weekvakjes(woord, dag):
    uit = ""
    for i, d in enumerate(["ma", "di", "wo", "do", "vr", "za"]):
        if i < dag: uit += f'<div><small>{d}</small>{woord[i]}</div>'
        elif i == dag: uit += f'<div class="nu"><small>{d}</small>{woord[i]}</div>'
        else: uit += f'<div class="nog"><small>{d}</small>?</div>'
    return f'<div class="vakjes">{uit}</div>'


def volgblok(tekst="Morgen een nieuwe zaak."):
    return f'<div class="volg"><div class="duif">{duif_svg("blij")}</div><p>{tekst}<span>Volg @detectiveduif · elke dag 07:30</span></p></div>'


def pagina_echt(z, woord):
    held = z.get("held", "")
    held = f'<div class="held">{held[4:]}</div>' if held.startswith("svg:") else (f'<div class="held">{emo(held, 150, 150, 264, rot=-6)}</div>' if held else "")
    stuur = f'<p class="stuur">Wie ken jij die dit niet {tijd(tellen_van(z))} kan?</p>' if "slotuitdaging" in schakelaars() else ""
    return f"""<div class="pag">{kopregels(z, "echt gebeurd")}
<div class="echt3"><div><p class="groot">Echt gebeurd.</p>
<p class="plaatsje"><s>{e(z['plaats'])}</s> heet echt <b>{e(z['echt_plaats'])}</b></p>
<div class="rijn"><p class="nieuws">{e(z['nieuws'])}</p>{held}</div><p class="bron">Bron: {e(z['bron'])}</p></div>
<div>{('<div class="week"><p>Weekwoord · spaar elke dag een letter</p>' + weekvakjes(woord, z['dag']) + '</div>') if woord else ''}{stuur}{volgblok()}</div></div></div>"""


def pagina_week(z, woord, dagen):
    lijst = "".join(f"<li><b>{d}</b>{e(t)}</li>" for d, t in dagen)
    return f"""<div class="pag">{kopregels(z, "weekwoord")}
<div class="echt3"><div><p class="groot">{e(woord)}!</p>
<p class="plaatsje">Zes zaken, zes letters. <b>Had jij 'm?</b></p><ul class="lijst">{lijst}</ul></div>
<div><div class="week"><p>Het weekwoord van deze week</p>{weekvakjes(woord, 6)}</div>{volgblok("Morgen een nieuw weekwoord.")}</div></div></div>"""


# ------------------------------------------------------------------ de proefweek
def proefweek():
    Z = []
    def zaak(**k): Z.append(k)
    zaak(nr=131, dag=0, techniek="Zoek 'm", sterk=1, plaats="Huppelthout", kop="Wallaby glipt weg", vraag="Waar zit de wallaby?",
         ballon="Roekoe. Ik zie 'm al.", ballon2="Roekoe. Tussen de bomen!", vraag2="Daar zit hij.", maak=lambda o: zoek(11, opl=o), held="1f998",
         echt_plaats="Kalmthout (België)", nieuws="Een ontsnapte wallaby wandelde dagenlang door Kalmthout en Essen.", bron="VRT NWS, 28 november 2026")
    zaak(nr=132, dag=1, techniek="Eén is anders", sterk=1, plaats="Eendattle", kop="12.209 badeendjes", vraag="Welk eendje zwemt verkeerd?",
         ballon="Roekoe. Eentje spoort niet.", ballon2="Roekoe. Tegen de stroom in.", vraag2="Deze kijkt de andere kant op.", maak=lambda o: anders(5, kol=5, rij=6, opl=o), held="svg:" + EEND,
         echt_plaats="Seattle (VS)", nieuws="Een vrouw uit Seattle heeft 12.209 badeendjes verzameld.", bron="UPI, 16 december 2026")
    zaak(nr=133, dag=2, techniek="Volg de draad", sterk=2, plaats="Rendinnen", kop="Lichtrendier ontvoerd", vraag="Welke draad liep naar het rendier?",
         ballon="Roekoe. Volg de draad.", ballon2="Roekoe. Stekker eruit, rendier weg.", maak=lambda o: draad(7, opl=o), held="1f98c",
         echt_plaats="Schinnen (Limburg)", nieuws="Uit een voortuin in Schinnen is een verlicht rendier gestolen.", bron="ZO-NWS, 9 december 2026")
    zaak(nr=134, dag=3, techniek="Verschillen", sterk=2, plaats="Kribvorst", kop="Kindje kwijt", vraag="Zoek de 3 verschillen.",
         ballon="Roekoe. Eén is de zaak.", ballon2="Roekoe. De kribbe is leeg!", vraag2="Dit is er veranderd.", maak=lambda o: verschil(3, opl=o), held="1f476",
         echt_plaats="Groot-Vorst (België)", nieuws="Uit de kerststal op de markt van Groot-Vorst is het kindje Jezus gestolen.", bron="VRT NWS, 13 december 2026")
    zaak(nr=135, dag=4, techniek="Wie was het?", sterk=2, plaats="Pakketana", kop="Pakje gepikt", vraag="Wie pakte het pakje?",
         ballon="Roekoe. Streep weg wie niet past.", maak=lambda o: wie(4, opl=o), held="1f4e6",
         echt_plaats="Santa Ana (VS)", nieuws="Een coyote stal een pakketje van de stoep voor een huis in Californië.", bron="UPI, 9 december 2026")
    zaak(nr=136, dag=5, techniek="Kraak de code", sterk=3, plaats="Kaartsga", kop="Kaart zonder afzender", vraag="Van wie is de kaart?",
         ballon="Roekoe. Gebruik de sleutel.", ballon2="Roekoe. Het was de buur!", vraag2="B-U-U-R: de buur.", maak=lambda o: code(2, opl=o), held="1f48c",
         echt_plaats="Sint Nicolaasga (Friesland)", nieuws="Het dorp krijgt al acht jaar een kerstkaart van een stel dat niemand kent.", bron="Hart van Nederland, 11 december 2026")
    zaak(nr=137, dag=6, techniek="Echt of nep?", sterk=1, plaats="Zondag", kop="Echt of verzonnen?", vraag="Welke kop heb ik verzonnen?", soort="week",
         ballon="Roekoe. Twee ken je al.", maak=lambda o: koppen3(1, [("1f998", "Wallaby wandelt dagenlang door dorp"), ("1f43a", "Coyote steelt pakje van de stoep")], ("1f427", "Pinguïn lift mee naar het strand"), opl=o),
         dagen=[("ma", "Kalmthout: wallaby op wandel"), ("di", "Seattle: 12.209 badeendjes"), ("wo", "Schinnen: rendier gestolen"),
                ("do", "Groot-Vorst: kindje kwijt"), ("vr", "Santa Ana: coyote pikt pakje"), ("za", "Sint Nicolaasga: de kerstkaart")])
    zaak(nr=138, dag=0, techniek="Ooggetuige", sterk=2, plaats="Santavidence", kop="Reuzenkerstman weg", soort="getuige", seed=6, held="1f385",
         echt_plaats="East Providence (VS)", nieuws="Bij een restaurant is een opblaaskerstman van bijna vier meter gestolen.", bron="NBC 10, 14 december 2026")
    zaak(nr=139, dag=1, techniek="Schaduwspel", sterk=2, plaats="Dinoblaine", kop="Dino langs de weg", vraag="Welke schaduw is van de dino?",
         ballon="Roekoe. Let op kop en staart.", ballon2="Roekoe. Geen hoed, wel een staart!", maak=lambda o: schaduw(3, opl=o), held="1f996",
         echt_plaats="Blaine (VS)", nieuws="De gestolen dino van een tankstation stond later gewoon langs de weg.", bron="UPI, 7 december 2026")
    return Z, "SNAVEL"


def paginas_van(z, woord):
    """Geeft [(naam, html)] en info."""
    if z.get("soort") == "getuige":
        v1, info = getuige(z["seed"], "kijk"); v2, _ = getuige(z["seed"], "vraag"); v3, _ = getuige(z["seed"], "opl")
        kijk = (pagina_vraag(z, "Onthoud dit beeld.", v1, "Kijk 5 tellen, veeg dan", "Roekoe. Onthoud alles.", "verdacht", "de vraag") if "cover_vraag" in schakelaars()
                else pagina(z, z["kop"], v1, "Kijk 5 tellen. Veeg dan.", "Roekoe. Onthoud alles.", "verdacht", "de vraag"))
        return [("1-kijk", kijk),
                ("2-vraag", pagina(z, z["kop"], v2, info["vraag"], "Roekoe. Niet terugvegen!", "verdacht", "oplossing")),
                ("3-opgelost", pagina(z, "Opgelost!", v3, f"{info['antwoord']}: {info['zin']}", "Roekoe. Zaak gesloten.", "blij", "echt gebeurd?", rood=True)),
                ("4-echt", pagina_echt(z, woord))], info
    v1, info = z["maak"](False); v2, _ = z["maak"](True)
    antw = info.get("antwoord")
    vraag2 = z.get("vraag2") or (f"Het was {antw}." if antw else "Opgelost.")
    if z["techniek"] == "Echt of nep?": vraag2 = f"{antw} heb ik verzonnen."
    ballon2 = z.get("ballon2") or ("Roekoe. " + info["zin"][0].upper() + info["zin"][1:] + "." if info.get("zin") else "Roekoe. Zaak gesloten.")
    p3 = pagina_week(z, woord, z["dagen"]) if z.get("soort") == "week" else pagina_echt(z, woord)
    zaak = (pagina_vraag(z, z["vraag"], v1, f"Lukt het {tijd(tellen_van(z), vraag=True)}?", z["ballon"], "verdacht", "antwoord") if "cover_vraag" in schakelaars()
            else pagina(z, z["kop"], v1, z["vraag"], z["ballon"], "verdacht", "oplossing"))
    return [("1-zaak", zaak),
            ("2-opgelost", pagina(z, "Opgelost!", v2, vraag2, ballon2, "blij", "weekwoord" if z.get("soort") == "week" else "echt gebeurd?", rood=True)),
            ("3-echt", p3)], info


async def render(uitmap, zaken, woord):
    from playwright.async_api import async_playwright
    uit = pathlib.Path(uitmap); uit.mkdir(parents=True, exist_ok=True)
    verslag = []
    async with async_playwright() as p:
        br = await p.chromium.launch(**({"executable_path": "/opt/pw-browsers/chromium"} if pathlib.Path("/opt/pw-browsers/chromium").exists() else {}))
        pg = await br.new_page(viewport={"width": 1080, "height": 1350})
        for z in zaken:
            paginas, info = paginas_van(z, woord)
            for naam, body in paginas:
                f = uit / f"_{z['nr']}-{naam}.html"
                f.write_text(f"<!doctype html><meta charset='utf-8'><style>{CSS}</style>{body}", encoding="utf-8")
                await pg.goto(f"file://{f}"); await pg.wait_for_timeout(250)
                over = await pg.evaluate("""() => { const p = document.querySelector('.pag'); const k = [...document.querySelectorAll('.kop,.mast,.vraag,.strip,.groot,.knipsel p,.cvkop,.cvonder')].filter(x => x.scrollWidth > x.clientWidth + 1).map(x => x.className)
                    .concat([...document.querySelectorAll('.cvvak')].filter(x => x.firstElementChild.clientHeight > x.clientHeight + 1).map(x => x.className));
                  const v = document.querySelector('.voet'); const b = document.querySelector('.ballon'); const g = document.querySelector('.veeg');
                  const bots = (b && g) ? b.getBoundingClientRect().right > g.getBoundingClientRect().left - 6 : false;
                  const klein = [...document.querySelectorAll('.pag *')].filter(x => x.children.length === 0 && !x.closest('svg') && x.textContent.trim() && parseFloat(getComputedStyle(x).fontSize) < 30).map(x => x.textContent.trim().slice(0, 12));
                  return [p.scrollHeight, p.scrollWidth, k, bots, klein] }""")
                await pg.screenshot(path=str(uit / f"{z['nr']}-{naam}.jpg"), type="jpeg", quality=90)
                if over[0] > 1352 or over[1] > 1082 or over[2] or over[3] or over[4]:
                    verslag.append(f"PAST NIET {z['nr']} {naam}: {over}")
                tekst = re.sub(r"<[^>]+>", " ", re.sub(r"<svg.*?</svg>|<script.*?</script>", " ", body, flags=re.S))
                if naam.startswith("1-"):
                    woorden1 = len([w for w in re.findall(r"[A-Za-zÀ-ÿ0-9][A-Za-zÀ-ÿ0-9'.@]*", tekst) if len(w) > 1 and w != "PERS"])
                f.unlink()
            verslag.append(f"{z['nr']} {z['techniek']:14s} dia's={len(paginas)} woorden_dia1={woorden1} uniek={info.get('uniek')} " + str({k: v for k, v in info.items() if k not in ("doel", "uniek")}))
        for v in varianten(zaken):
            f = uit / f"_{v['naam']}.html"
            f.write_text(f"<!doctype html><meta charset='utf-8'><style>{CSS}</style>{v['html']}", encoding="utf-8")
            await pg.goto(f"file://{f}"); await pg.wait_for_timeout(250)
            await pg.screenshot(path=str(uit / f"{v['naam']}.jpg"), type="jpeg", quality=90)
            f.unlink()
        await br.close()
    return verslag


def test(n):
    """Testkaart-check 'regels en engine': elke techniek n keer maken en nakijken."""
    T = collections.OrderedDict()
    T["Zoek 'm"] = lambda s: zoek(s)[1]
    T["Eén is anders"] = lambda s: anders(s)[1]
    T["Volg de draad"] = lambda s: draad(s)[1]
    T["Verschillen"] = lambda s: verschil(s)[1]
    T["Wie was het?"] = lambda s: wie(s)[1]
    T["Kraak de code"] = lambda s: code(s, woord=random.Random(s).choice(["BUUR", "OMA", "TANTE", "BAKKER", "DUIF"]), afleiders="OMAKSLEN")[1]
    T["Echt of nep?"] = lambda s: koppen3(s, [("1f998", "a"), ("1f43a", "b")], ("1f427", "c"))[1]
    T["Ooggetuige"] = lambda s: getuige(s)[1]
    T["Schaduwspel"] = lambda s: schaduw(s)[1]
    for naam, f in T.items():
        goed, fout, extra = 0, [], collections.Counter()
        waarden = collections.defaultdict(list)
        for s in range(1, n + 1):
            try:
                i = f(s)
            except Exception as ex:
                fout.append(f"seed {s}: {ex}"); continue
            ok = bool(i.get("uniek")) and i.get("elke_aanwijzing_nodig", True)
            goed += ok
            if not ok: fout.append(f"seed {s}: {i}")
            if "antwoord" in i: extra[str(i["antwoord"])[:6]] += 1
            for k in ("zichtbaar", "kruisingen", "maat_op_telefoon", "min_hoek"):
                if k in i: waarden[k].append(i[k])
        w = "; ".join(f"{k} {min(v)}–{max(v)} (gem {sum(v) / len(v):.1f})" for k, v in waarden.items())
        print(f"{naam:15s} {goed}/{n} geldig | {w} | antwoorden: {dict(sorted(extra.items())) if len(extra) <= 8 else str(len(extra)) + ' verschillende'}")
        for regel in fout[:3]: print("   FOUT", regel)


MENSEN = ["1f468", "1f469", "1f474", "1f475", "1f9d4", "1f471"]


def varianten(zaken):
    """Extra beelden voor de smaakkeuzes: mensen in plaats van dieren, en krantgrijs in plaats van kleur."""
    z135 = dict([z for z in zaken if z["nr"] == 135][0]); z131 = dict([z for z in zaken if z["nr"] == 131][0])
    v, _ = wie(4, alle_koppen=MENSEN, dader_kop="1f468")
    a = dict(z135); a["nr"] = "135"
    v2, _ = zoek(11)
    return [dict(z135, naam="135-variant-mensen", html=pagina(z135, z135["kop"], v, z135["vraag"], z135["ballon"], "verdacht", "oplossing")),
            dict(z131, naam="131-variant-grijs", html=pagina(z131, z131["kop"], v2, z131["vraag"], z131["ballon"], "verdacht", "oplossing", extra="grijs"))]


if __name__ == "__main__":
    if sys.argv[1] == "--test":
        test(int(sys.argv[2]))
    else:
        zaken, W = proefweek()
        for regel in asyncio.run(render(sys.argv[1], zaken, W)):
            print(regel)
