#!/usr/bin/env python3
"""Kiest elke avond tien verschillende speurtechnieken en keurt daarna of de tien versies echt klaar zijn.

  python3 mix.py kies NNN            tien technieken voor editie NNN (plus reserves), vanuit de repo-root
  python3 mix.py keur NNN            controleert kandidaten/NNN; eindigt met OK of met alles wat niet klopt

Regels: tien verschillende technieken, geen enkele zat gisteren in de keuze, wat in de laatste vijf geplaatste
edities zat valt af, hooguit drie uit één familie en minstens vijf families. Wat het langst niet gemaakt is gaat voor."""
import collections, datetime, json, pathlib, random, sys

AANTAL, LETTERS = 10, "abcdefghij"
# techniek: (familie, functie, wanneer past hij bij het nieuws)
SOORTEN = {
    "Zoek 'm": ("kijken", "duif2.zoek", "ontsnapt of verstopt dier"),
    "Eén is anders": ("kijken", "duif2.anders / kandidaten/009 bokken()", "verzameling, kudde, veel van hetzelfde"),
    "Verschillen": ("kijken", "duif3.verschillen", "iets is veranderd of verdwenen op één plek"),
    "Ooggetuige": ("kijken", "duif2.getuige", "diefstal met camerabeelden"),
    "Schaduwspel": ("kijken", "duif2.schaduw / kandidaten/009 schaduw6()", "opvallend silhouet, iets in de lucht"),
    "Welk stukje past?": ("kijken", "duif3.stukje", "drukke plek, iets kapot of kwijt"),
    "Tel mee": ("kijken", "duif4.tel", "grote aantallen, telling, record"),
    "Wie was het?": ("logica", "duif2.wie(zwaar=True)", "dader met signalement"),
    "Wie woont waar?": ("logica", "duif3.wiewoont", "buurt, straat, spullen die verhuizen"),
    "Sudoku": ("logica", "duif3.sudoku", "zes spullen uit het bericht"),
    "Wie liegt?": ("logica", "duif4.liegt", "smoesjes, onbekende dader, bekentenis"),
    "Verstopveld": ("logica", "duif4.verstop", "iets begraven, verstopt of gevonden met een detector"),
    "Doolhof": ("route", "duif3.doolhof", "verdwaald, ontsnapt, op zoek naar de uitgang"),
    "Volg de draad": ("route", "duif2.draad", "touw, snoer, lichtjes, vastzitten"),
    "Kaats de straal": ("route", "duif4.straal", "licht, laser, spiegel, lampjes"),
    "Spring mee": ("route", "duif4.spring", "springend of vluchtend dier, omweg"),
    "Reken mee": ("rekenen", "duif3.reken", "prijzen, aantallen, boodschappen"),
    "Weegschaal": ("rekenen", "duif4.weeg", "zwaar, licht, dik dier, gewicht"),
    "Lucifers": ("rekenen", "duif4.lucifers", "rekenfout, foute rekening, vreemd getal"),
    "Kraak de code": ("taal", "duif2.code", "briefje, kaart, geheime boodschap"),
    "Beeldcode": ("taal", "duif3.beeldcode", "briefje zonder afzender"),
    "Rebus": ("taal", "duif4.rebus", "één sterk woord vat het bericht samen"),
    "Woordzoeker": ("taal", "duif4.woordzoeker", "bericht met veel spullen; één is kwijt"),
    "Kubus": ("ruimte", "duif3.kubus", "doos, pakje, dobbelsteen, puzzel"),
    "Gedraaid": ("ruimte", "duif4.gedraaid", "sporen, sleutel, bouwwerk, koekjes"),
    "Onderop": ("ruimte", "duif4.onderop", "stapel, rommel, hout, omgevallen spullen"),
    "Patroon": ("ruimte", "duif4.patroon", "drie dieren of spullen uit het bericht"),
    "Echt of nep?": ("weten", "duif2.koppen3", "alleen op zondag: drie koppen van de week"),
}


def info(p):
    try: return json.load(open(p / "info.json", encoding="utf-8"))
    except (OSError, ValueError): return {}


def techniek(p):
    i = info(p); t = i.get("techniek")
    # tot en met 010 heette de code zonder sleutel ook 'Kraak de code'
    return "Beeldcode" if t == "Kraak de code" and "elk_plaatje_nodig" in i.get("controle", {}) else t


def nummers(map_, voor):
    p = pathlib.Path(map_)
    return sorted((q for q in p.iterdir() if q.is_dir() and q.name.isdigit() and int(q.name) < voor), key=lambda q: int(q.name)) if p.is_dir() else []


def verleden(nr):
    kand = [{techniek(o) for o in q.iterdir() if o.is_dir()} - {None} for q in nummers("kandidaten", nr)]
    geplaatst = [techniek(q) for q in nummers("edities", nr)][-5:]
    return kand, {t for t in geplaatst if t}


def is_zondag(nr):
    return (datetime.date(2026, 12, 26) + datetime.timedelta(days=nr - 10)).weekday() == 6


def geldig(set_):
    f = collections.Counter(SOORTEN[t][0] for t in set_)
    return max(f.values()) <= 3 and len(f) >= 5


def kies(nr, zondag):
    kand, geplaatst = verleden(nr)
    gisteren = kand[-1] if kand else set()
    leeftijd = {t: next((i for i, s in enumerate(reversed(kand)) if t in s), 99) for t in SOORTEN}
    pool = [t for t in SOORTEN if t not in gisteren and t not in geplaatst and (zondag or t != "Echt of nep?")]
    if len(pool) < AANTAL: pool = [t for t in SOORTEN if t not in gisteren and (zondag or t != "Echt of nep?")]
    r = random.Random(nr)
    for _ in range(5000):
        volg = sorted(pool, key=lambda t: (-min(leeftijd[t], 12) + r.random() * 4)); uit = []
        for t in volg:
            if sum(SOORTEN[x][0] == SOORTEN[t][0] for x in uit) < 3: uit.append(t)
            if len(uit) == AANTAL: break
        if len(uit) == AANTAL and geldig(uit): return uit, [t for t in volg if t not in uit]
    raise SystemExit("geen geldige mix")


def keur(nr):
    map_ = pathlib.Path("kandidaten") / f"{nr:03d}"; fout = []; soort, url, plaats = [], [], []
    for l in LETTERS:
        p = map_ / l; i = info(p)
        if not i: fout.append(f"{l.upper()}: ontbreekt of geen info.json"); continue
        for f in ("caption.txt", "oplossing-reactie.txt", "notitie.txt"):
            if not (p / f).is_file() or not (p / f).read_text(encoding="utf-8").strip(): fout.append(f"{l.upper()}: {f} ontbreekt")
        if len(list(p.glob("*.jpg"))) < 3: fout.append(f"{l.upper()}: minder dan drie dia's")
        c = i.get("controle", {})
        if c.get("uniek") is not True or c.get("elke_aanwijzing_nodig", True) is not True: fout.append(f"{l.upper()}: niet precies één oplossing")
        soort.append(techniek(p)); url.append(i.get("url")); plaats.append(i.get("plaats"))
    for t in soort:
        if t not in SOORTEN: fout.append(f"onbekende techniek: {t} (zet hem in SOORTEN)")
    bekend = [t for t in soort if t in SOORTEN]
    for t, n in collections.Counter(soort).items():
        if n > 1: fout.append(f"techniek {t} komt {n}x voor")
    if bekend and not geldig(bekend): fout.append("te veel uit één familie (max 3) of minder dan 5 families")
    kand, _ = verleden(nr)
    dubbel = set(soort) & (kand[-1] if kand else set())
    if dubbel: fout.append(f"zat gisteren ook in de keuze: {', '.join(sorted(dubbel))}")
    if any(n > 2 for n in collections.Counter(url).values()): fout.append("één bericht is voor meer dan twee versies gebruikt")
    if len(set(url)) < 5: fout.append("minder dan vijf verschillende berichten")
    if len(set(plaats)) < len(plaats): fout.append("twee versies met dezelfde plaatsnaam")
    try:
        a = json.load(open(map_ / "advies.json", encoding="utf-8"))
        if a["letter"].lower() not in LETTERS or not a["waarom"].strip(): fout.append("advies.json: letter of waarom klopt niet")
        if set(k.lower() for k in a["scores"]) != set(LETTERS): fout.append("advies.json: niet elke versie heeft een score")
        else:
            tot = {k.lower(): sum(v.values()) for k, v in a["scores"].items()}
            if tot[a["letter"].lower()] < max(tot.values()): fout.append("advies.json: het advies heeft niet de hoogste score")
    except (OSError, ValueError, KeyError, AttributeError) as ex: fout.append(f"advies.json ontbreekt of is kapot ({ex!r})")
    return fout


if __name__ == "__main__":
    nr = int(sys.argv[2])
    if sys.argv[1] == "kies":
        gekozen, reserve = kies(nr, is_zondag(nr))
        for t in gekozen: print(f"{t:18s} {SOORTEN[t][0]:8s} {SOORTEN[t][1]:42s} past bij: {SOORTEN[t][2]}")
        print("Reserve:", ", ".join(reserve))
    else:
        f = keur(nr); print("\n".join(f) if f else "OK: tien versies, allemaal compleet"); sys.exit(bool(f))
