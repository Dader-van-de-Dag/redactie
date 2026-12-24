"""Vijf opties voor editie 009 (vr 25-12-2026, eerste kerstdag), elk een andere speurtechniek, zwaarste niveau.
Alle vijf technieken zaten gisteravond niet in de vijf: Welk stukje past?, Zoek 'm, Schaduwspel, Eén is anders, Sudoku.
Nieuw: schaduw6() = zes gedraaide schaduwen (één klopt, één gespiegeld, vier missen een stukje) en
bokken() = zestig strobokken die beide kanten op kijken; precies één mist een lint.
Gebruik: python3 kandidaten/009/maak.py  (vanuit de repo-root)"""
import asyncio, json, pathlib, random, shutil, sys
HIER = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HIER.parent.parent / ".claude/skills/dagkrant/scripts"))
import duif2 as d
import duif3 as t
d.varianten = lambda z: []
L = []
def z(**k): L.append(dict(k, dag=4, sterk=3))

PARK = ["1f332", "1f333", "1f341", "1f342", "1f330", "1f355", "1f355", "1f3e0", "26c4", "1f426", "1f408", "1f6b2", "1f384", "1f9e3", "1f697", "1f99d"]
RADAR = ["1f385", "1f98c", "1f6f7", "1f381", "2b50", "1f36a"]


def bok(mist=None):
    """Strobok met rode linten: hals, buik en vier poten. mist = nummer van de poot zonder lint."""
    poten = [(24, 0), (36, 1), (62, 2), (74, 3)]
    p = "".join(f'<rect x="{x}" y="52" width="9" height="29" fill="#E9BE4A"/>' for x, _ in poten)
    lint = "".join(f'<rect x="{x}" y="62" width="9" height="9" fill="{d.ROOD}" stroke-width="2.5"/>' for x, n in poten if n != mist)
    return (f'<svg viewBox="0 0 100 84"><g stroke="{d.INK}" stroke-width="3.5" stroke-linejoin="round" stroke-linecap="round">{p}{lint}'
            f'<path d="M84 38 L94 30" fill="none" stroke-width="6"/><path d="M22 34 H84 V56 H22 Z" fill="#F4CF66"/>'
            f'<rect x="48" y="34" width="10" height="22" fill="{d.ROOD}" stroke-width="2.5"/>'
            f'<path d="M22 50 L14 26 L28 20 L40 34 Z" fill="#F4CF66"/><path d="M17 36 L32 27 L36 33 L20 44 Z" fill="{d.ROOD}" stroke-width="2.5"/>'
            f'<path d="M28 14 L12 14 L3 27 L9 32 L28 26 Z" fill="#F4CF66"/><path d="M8 32 L10 42" fill="none"/>'
            f'<path d="M22 14 C28 -2 52 0 52 16 C52 24 42 25 41 18" fill="none" stroke-width="8"/>'
            f'<path d="M22 14 C28 -2 52 0 52 16 C52 24 42 25 41 18" fill="none" stroke="#E9BE4A" stroke-width="3"/></g>'
            f'<circle cx="17" cy="20" r="2.4" fill="{d.INK}"/></svg>')


def bokken(seed, opl=False, kol=10, rij=6):
    """Eén is anders: zestig bokken, willekeurig gespiegeld (telt dus niet), precies één mist een lint om een poot."""
    r = random.Random(seed)
    doel = (r.randrange(1, rij - 1), r.randrange(1, kol - 1)); poot = r.randrange(4)
    cw, ch = d.SW / kol, (d.SH - 12) / rij; s = 93
    sneeuw = d.sneeuw(r, 60, 6, d.SH - 6).replace(d.WIT, "#FFFFFF")
    uit = [f'<svg class="bg" viewBox="0 0 {d.SW} {d.SH}"><rect width="{d.SW}" height="{d.SH}" fill="#BCD3DC"/>{sneeuw}</svg>']
    for y in range(rij):
        for x in range(kol):
            is_doel = (y, x) == doel
            cx, cy = cw * (x + .5), 6 + ch * (y + .5) + r.uniform(-9, 9)
            cls = "" if is_doel or not opl else "dim"
            uit.append(f'<div class="eend {cls}" style="left:{cx:.0f}px;top:{cy:.0f}px;width:{s}px;transform:translate(-50%,-50%) rotate({r.uniform(-4, 4):.1f}deg) scaleX({r.choice([-1, 1])})">{bok(poot if is_doel else None)}</div>')
            if is_doel: plek = (cx, cy)
    if opl: uit.append(d.cirkel(*plek, 62, 58))
    return "".join(uit), dict(aantal=kol * rij, plek=(doel[0] + 1, doel[1] + 1), poot=poot, uniek=True)


# plekken van een hap in de hagedis (deel van de maat, vanaf het midden) en hoe groot die hap is
HAP = {"staartpunt": (-.325, .43, .19), "rechterpoot": (.44, -.235, .17), "linkerpoot": (-.155, -.125, .155), "binnenpoot": (.125, .165, .155)}


def schaduw6(seed, opl=False, doel="1f98e"):
    """Zwaar schaduwspel: zes gedraaide schaduwen van dezelfde hagedis. Eén klopt, één is gespiegeld, vier missen een stukje."""
    r = random.Random(seed)
    opties = ["goed", "spiegel"] + list(HAP); r.shuffle(opties)
    hoeken = r.sample([0, 60, 120, 180, 240, 300], 6)
    S, B, H = 164, 206, 322
    kaarten = []
    for i, (w, hk) in enumerate(zip(opties, hoeken)):
        fig = d.emo(doel, S / 2, S / 2, S, ink=0, flip=(w == "spiegel"), style="filter:brightness(0);")
        if w in HAP:
            hx, hy, m = HAP[w]; m *= S
            fig += f'<i class="hap" style="left:{S / 2 + hx * S:.0f}px;top:{S / 2 + hy * S:.0f}px;width:{m:.0f}px;height:{m:.0f}px;margin:-{m / 2:.0f}px 0 0 -{m / 2:.0f}px"></i>'
        cls = "schim" + ((" goed" if w == "goed" else " fout") if opl else "")
        kaarten.append(f'<div class="{cls}" style="width:{B}px;height:{H - 40}px"><div class="binnen"><div style="position:absolute;left:{(B - 12 - S) / 2:.0f}px;top:32px;width:{S}px;height:{S}px;transform:rotate({hk}deg) scale(.92)">{fig}</div></div><b class="letter">{"ABCDEF"[i]}</b></div>')
    balk = lambda x1, y1, x2, y2: f'<path d="M{x1} {y1} L{x2} {y2}" stroke="{d.INK}" stroke-width="30" stroke-linecap="square"/><path d="M{x1} {y1} L{x2} {y2}" stroke="#C98F4E" stroke-width="20" stroke-linecap="square"/>'
    bg = (f'<svg class="bg" viewBox="0 0 {d.SW} {d.SH}"><rect width="{d.SW}" height="{d.SH}" fill="#8CC7DE"/><circle cx="62" cy="64" r="36" fill="#F4C430" stroke="{d.INK}" stroke-width="4"/>'
          f'<rect y="640" width="{d.SW}" height="100" fill="#D9C08C" stroke="{d.INK}" stroke-width="4"/>'
          + balk(30, 640, 30, 330) + balk(290, 640, 290, 330) + balk(10, 330, 310, 330) + balk(10, 330, 160, 170) + balk(310, 330, 160, 170) + balk(30, 620, 290, 440) + '</svg>')
    rooster = f'<div style="position:absolute;right:16px;top:20px;width:642px;display:grid;grid-template-columns:repeat(3,{B}px);gap:62px 12px">{"".join(kaarten)}</div>'
    antw = "ABCDEF"[opties.index("goed")]
    return bg + d.emo(doel, 160, 400, 236) + rooster, dict(antwoord=antw, uniek=opties.count("goed") == 1 and len(set(opties)) == 6,
                                                            soorten=dict(zip("ABCDEF", opties)), hoeken=hoeken)


def radar(seed, opl=False):
    h, info = t.sudoku(seed, items=RADAR, opl=opl, max_vast=10, min_kand=4)
    ringen = "".join(f'<circle cx="860" cy="640" r="{q}" fill="none" stroke="#3F8F66" stroke-width="4"/>' for q in range(60, 1100, 90))
    return h.replace('fill="#D9C9A6"/>', f'fill="#173B2C"/>{ringen}'), info


z(nr="009-A", techniek="Welk stukje past?", plaats="Pizzamilton", kop="Stuk pizza gepikt", vraag="Welk stukje past in het gat?",
  ballon="Roekoe. Let op de randen.", ballon2="Roekoe. Geen kruimel over.", vraag2=None,
  maak=lambda o: t.stukje(SEED_A, decor=PARK, held="1f43f", opl=o), held="1f355",
  echt_plaats="Hamilton (Canada)", nieuws="Een eekhoorn zat op een tak een hele pizzapunt op te eten. De video ging de wereld over. Of hij de punt kreeg of pikte, weet niemand.",
  bron="UPI, 24 december 2026", url="https://www.upi.com/Odd_News/2026/12/24/canada-squirrel-pizza-hamilton-ontario/9091798117721")
z(nr="009-B", techniek="Zoek 'm", plaats="Knaagdorst", kop="Konijn duikt onder", vraag="Waar zit het konijn?",
  ballon="Roekoe. Kerst is spannend.", ballon2="Roekoe. Weer een jaar gered.", vraag2="Daar zit ze.",
  maak=lambda o: d.zoek(SEED_B, doel="1f407", lijkt=("1f9a1", "1f99d", "1f43f"), opl=o, zicht=(.24, .34)), held="1f407",
  echt_plaats="Dorst (Brabant)", nieuws="Konijn Kees is ongeveer 17 jaar en nog altijd fit. Ze viert kerst gewoon weer mee met de familie. Op tafel komt gourmet, en daar zit geen konijn bij.",
  bron="Omroep Brabant, 21 december 2026", url="https://www.omroepbrabant.nl/nieuws/6040131/konijn-van-deze-joep-overleeft-de-kerst-wel-al-17-jaar-op-rij")
z(nr="009-C", techniek="Schaduwspel", plaats="Zonvaraankust", kop="Draak op zolder", vraag="Welke schaduw klopt precies?",
  ballon="Roekoe. Ze zijn wel gedraaid.", ballon2="Roekoe. Alle tenen geteld.", vraag2=None,
  maak=lambda o: schaduw6(SEED_C, o), held="1f98e",
  echt_plaats="Sunshine Coast (Australië)", nieuws="In een huis in aanbouw lag een enorme varaan op de dakbalken. Een reptielenvanger klom de ladder op en pakte hem bij zijn staart. Hij is weer vrij in de natuur.",
  bron="UPI, 24 december 2026", url="https://www.upi.com/Odd_News/2026/12/24/australia-sunshine-coast-snake-catchers-lizard-rafters/1111798114509")
z(nr="009-D", techniek="Eén is anders", plaats="Gävlemek", kop="Zestig bokken", vraag="Welke bok mist een lint?",
  ballon="Roekoe. Kijkrichting telt niet.", ballon2="Roekoe. Eén pootje bloot.", vraag2=None,
  maak=lambda o: bokken(SEED_D, o), held="svg:" + bok().replace("<svg ", '<svg style="height:300px" '),
  echt_plaats="Gävle (Zweden)", nieuws="De reuzenbok van stro bestaat zestig jaar. Ruim veertig keer ging hij kapot, meestal door vuur. Op 24 december stond hij nog overeind.",
  bron="Gävleportalen; gavlegoat.com (24-12-2026)", url="https://gavleportalen.se/nyheter/gavlebocken")
z(nr="009-E", techniek="Sudoku", plaats="Colorahoho", kop="Kerstman op radar", vraag="Wat hoort op het vraagteken?",
  ballon="Roekoe. Elk ding één keer per rij, kolom en blok.", ballon2="Roekoe. Druk luchtruim.", vraag2=None,
  maak=lambda o: radar(SEED_E, o), held="1f385",
  echt_plaats="Colorado Springs (VS)", nieuws="Voor het 71e jaar volgde het leger de kerstman op de radar. Ruim duizend vrijwilligers namen de telefoon op. Het begon in 1955 met een verkeerd nummer in een advertentie.",
  bron="PinkNews, 24 december 2026", url="https://www.thepinknews.com/2026/12/24/norad-santa-tracker-2026/")
SEED_A, SEED_B, SEED_C, SEED_D, SEED_E = 3, 12, 5, 7, 15
NAAM = {"1f385": "de kerstman", "1f98c": "het rendier", "1f6f7": "de slee", "1f381": "het cadeau", "2b50": "de ster", "1f36a": "het koekje"}
for zz in L:
    i = zz["maak"](False)[1]
    if zz["nr"].endswith("A"): zz["vraag2"] = f"Stukje {i['antwoord']} sluit overal aan."
    if zz["nr"].endswith("C"): zz["vraag2"] = f"Schaduw {i['antwoord']} is compleet."
    if zz["nr"].endswith("D"): zz["vraag2"] = f"Rij {i['plek'][0]}, bok {i['plek'][1]} mist een lint."
    if zz["nr"].endswith("E"): zz["vraag2"] = f"{i['antwoord']}: {NAAM[i['symbool']]}."

if __name__ == "__main__":
    tmp = HIER / "_render"
    for r in asyncio.run(d.render(str(tmp), L, None)): print(r)
    for zz in L:
        letter = zz["nr"][-1].lower(); doel = HIER / letter
        doel.mkdir(exist_ok=True)
        for f in doel.glob("*.jpg"): f.unlink()
        for f in sorted(tmp.glob(f"{zz['nr']}-*.jpg")):
            f.rename(doel / f.name.replace(zz["nr"] + "-", ""))
        info = {k: zz[k] for k in ("techniek", "plaats", "kop", "echt_plaats", "nieuws", "bron", "url")}
        info["vraag"] = zz["vraag"]; _, extra = zz["maak"](False)
        info["controle"] = {k: (list(v) if isinstance(v, tuple) else v) for k, v in extra.items() if k not in ("indeling", "doel")}
        json.dump(info, open(doel / "info.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    shutil.rmtree(tmp)
