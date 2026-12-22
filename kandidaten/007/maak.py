"""Vijf opties voor editie 007 (wo 23-12-2026), elk een andere speurtechniek, zwaarste niveau.
Alle vijf technieken zaten gisteravond niet in de vijf: Zoek 'm, Kraak de code, Eén is anders, Wie woont waar?, Welk stukje past?
Gebruik: python3 kandidaten/007/maak.py  (vanuit de repo-root)"""
import asyncio, json, pathlib, shutil, sys
HIER = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HIER.parent.parent / ".claude/skills/dagkrant/scripts"))
import duif2 as d
import duif3 as t
d.varianten = lambda z: []
L = []
def z(**k): L.append(dict(k, dag=2, sterk=3))

KAT = ["1f369", "1f42d", "1f426", "1f514", "1f3ba", "1f941", "1f3c6", "1f9f6", "1f3b7", "1f3b8"]
KAT = [c for c in KAT if (d.TW / f"{c}.svg").exists()]
STRAAT = ["1f693", "1f697", "1f699", "1f68c", "1f3e0", "1f3e1", "1f332", "1f333", "1f3a7", "1f6b2", "1f6d2", "1f415", "1f408", "1f6a9", "1f384", "1f4f7"]
# Fles met een krantenbriefje erin; alleen de helling van het briefje verschilt bij spiegelen.
FLES = f'''<svg viewBox="0 0 62 84"><g stroke="{d.INK}" stroke-width="4" stroke-linejoin="round" stroke-linecap="round">
<path d="M24 12 H38 V26 C38 33 51 34 51 45 V75 Q51 81 45 81 H17 Q11 81 11 75 V45 C11 34 24 33 24 26 Z" fill="#8CC9A1"/>
<rect x="24" y="3" width="14" height="10" rx="2" fill="#B9834E"/>
<g transform="rotate(24 31 59)"><rect x="22" y="43" width="18" height="32" fill="{d.WIT}" stroke-width="3"/><path d="M27 51 H35 M27 58 H35 M27 65 H35" stroke-width="2.5"/></g></g></svg>'''


def flessen(seed, opl=False):
    """Eén is anders met 77 flessen: in precies één fles helt het briefje de andere kant op."""
    oud = d.EEND
    d.EEND = FLES
    try:
        h, info = d.anders(seed, kol=11, rij=7, opl=opl)
        if opl:  # ruimere cirkel: een fles is hoger dan een badeend
            x, y, s = info["doel"]
            h = h.replace(d.cirkel(x, y, s * .62, s * .56), d.cirkel(x, y, 58, 66))
    finally:
        d.EEND = oud
    h = h.replace('fill="#BFDDE4"', 'fill="#E3D2AE"').replace('stroke="#9CC3CE"', 'stroke="#D3BF95"')
    info["plek"] = (info["plek"][0] + 1, info["plek"][1] + 1)
    return h, info


def kroegcode(seed, opl=False):
    """Kraak de code op een oorkonde in plaats van een kerstkaart."""
    oud = d.SYMBOLEN
    d.SYMBOLEN = KAT
    try:
        h, info = d.code(seed, woord="KROEG", afleiders="BUS", opl=opl)
    finally:
        d.SYMBOLEN = oud
    h = h.replace("Fijne dagen!", "Miauw: 82,7 dB").replace("groetjes van", "zo luid als een volle").replace("/1f54a.svg", "/1f408.svg")
    return h.replace('<p class="groet">', '<p class="groet" style="font-size:66px;margin-right:110px">'), info


z(nr="007-A", techniek="Zoek 'm", plaats="Zevengeiten", kop="Geit weer weg", vraag="Waar verstopt de geit zich?",
  ballon="Roekoe. Een schaap telt niet.", ballon2="Roekoe. Achter een boom.", vraag2="Daar staat ze.",
  maak=lambda o: d.zoek(SEED_A, doel="1f410", lijkt=("1f411", "1f40e", "1f415"), opl=o, zicht=(.30, .40)), held="1f410",
  echt_plaats="Zevenbergen (Brabant)", nieuws="Twee geiten liepen 's avonds langs de provinciale weg. Politie en handhaving brachten ze terug, waarna ze prompt nog een keer ontsnapten. Nu zijn ze weer thuis.",
  bron="Omroep Brabant, 21 december 2026", url="https://www.omroepbrabant.nl/nieuws/6040236/geiten-ontsnappen-twee-keer-en-belanden-langs-de-n389-bij-zevenbergen")
z(nr="007-B", techniek="Kraak de code", plaats="Nottingmiauw", kop="Luidste kat ooit", vraag="Zo luid als een volle ...?",
  ballon="Roekoe. Gebruik de sleutel.", ballon2="Roekoe. Mijn oren suizen.", vraag2="K-R-O-E-G: een volle kroeg.",
  maak=lambda o: kroegcode(SEED_B, o), held="1f408",
  echt_plaats="Nottingham (Engeland)", nieuws="De dove kat Donut heeft het wereldrecord luidste miauw: 82,7 decibel. Dat is zo hard als een volle kroeg. Toen de jury langskwam, was hij juist stil.",
  bron="Guinness World Records, 18 december 2026", url="https://www.guinnessworldrecords.com/news/2026/12/instagram-star-donut-is-officially-the-loudest-cat-in-the-world-after-record-meow")
z(nr="007-C", techniek="Eén is anders", plaats="Flesseren", kop="Nieuws in een fles", vraag="Welk briefje helt verkeerd?",
  ballon="Roekoe. 76 keer hetzelfde.", ballon2="Roekoe. Scheef nieuws.", vraag2="Dit briefje helt de andere kant op.",
  maak=lambda o: flessen(SEED_C, o), held="svg:" + FLES.replace("<svg ", '<svg style="height:300px" '),
  echt_plaats="Someren (Brabant)", nieuws="Een inwoner bouwde een kerstboom van 365 flessen. In elke fles zit een papiertje met het nieuws van één dag uit het jaar.",
  bron="Omroep Brabant, 20 december 2026", url="https://www.omroepbrabant.nl/nieuws/6039934/van-prachtig-tot-knotsgek-dit-zijn-de-10-opvallendste-kerstbomen")
z(nr="007-D", techniek="Wie woont waar?", plaats="Knorflower", kop="Varken zoekt baas", vraag="In welk huis zit het varken?",
  ballon="Roekoe. Alle tips kloppen.", ballon2="Roekoe. Knor gevonden.", vraag2=None,
  maak=lambda o: t.wiewoont(SEED_D, dingen=("1f416", "1f95b", "1f9e3", "1f3ee"), opl=o), held="1f416",
  echt_plaats="Bellflower, Californië (VS)", nieuws="Agenten vingen een wit varken dat los door de straten liep. Ze gaven het eten en noemden het Yogurt. Het zit nu in een asiel, want niemand weet van wie het is.",
  bron="MyNewsLA, 20 december 2026", url="https://mynewsla.com/crime/2026/12/20/sheriffs-deputies-collar-pig-on-the-loose-in-bellflower-2/")
z(nr="007-E", techniek="Welk stukje past?", plaats="Emurray", kop="Emoe op de weg", vraag="Welk stukje past in het gat?",
  ballon="Roekoe. Let op de randen.", ballon2="Roekoe. Kan niet eens vliegen.", vraag2=None,
  maak=lambda o: t.stukje(SEED_E, decor=STRAAT, held="emoe", opl=o), held="emoe",
  echt_plaats="Murray, Kentucky (VS)", nieuws="Een emoe rende over straat. Na twintig minuten was het dier gevangen, met een koptelefoonhoes over de kop. De eigenaars hadden nog niets gemist.",
  bron="Murray Ledger & Times, 21 december 2026", url="https://www.murrayledger.com/news/loose-emu-captured-after-multi-agency-effort/article_802fb441-db44-44e0-8c6f-203d83621b82.html")
SEED_A, SEED_B, SEED_C, SEED_D, SEED_E = 4, 6, 13, 5, 3
for zz in L:
    if zz["vraag2"] is None:
        a = zz["maak"](False)[1]["antwoord"]
        zz["vraag2"] = f"Huis {a}. Daar zit het varken." if zz["nr"].endswith("D") else f"Stukje {a} sluit overal aan."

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
