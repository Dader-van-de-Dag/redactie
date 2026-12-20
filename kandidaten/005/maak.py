"""Vijf opties voor editie 005 (ma 21-12-2026), elk een andere speurtechniek, zwaarste niveau.
Alle vijf technieken zaten gisteravond niet in de vijf: Doolhof, Zoek 'm, Ooggetuige, Kraak de code, Wie woont waar?
Gebruik: python3 kandidaten/005/maak.py  (vanuit de repo-root)"""
import asyncio, json, pathlib, shutil, sys
HIER = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HIER.parent.parent / ".claude/skills/dagkrant/scripts"))
import duif2 as d
import duif3 as t
d.varianten = lambda z: []
L = []
def z(**k): L.append(dict(k, dag=0, sterk=3))

MUSEUM = ["1f5bc", "1f5ff", "1f511", "1f50d", "1f4f7", "1f3c6", "2b50", "1f56f", "1f9ed", "1f5dd"]


def museumcode(seed, opl=False):
    """Kraak de code op een museumbordje in plaats van een kerstkaart."""
    oud = d.SYMBOLEN
    d.SYMBOLEN = MUSEUM
    try:
        h, info = d.code(seed, woord="HOOFD", afleiders="VTRAKS", opl=opl)
    finally:
        d.SYMBOLEN = oud
    h = h.replace("Fijne dagen!", "Museum").replace("groetjes van", "na 130 jaar terug:").replace("/1f54a.svg", "/1f3db.svg")
    return h, info


z(nr="005-A", techniek="Doolhof", plaats="Kapipai", kop="Waterzwijn zoek", vraag="Welke ingang leidt naar huis?",
  ballon="Roekoe. Vier dagen dwalen.", ballon2="Roekoe. Zelf thuisgekomen.", vraag2="Ingang D, de lange weg.",
  maak=lambda o: t.doolhof(SEED_A, buit="1f3e1", opl=o), held="1f3e1",
  echt_plaats="Pai (Thailand)", nieuws="Een ontsnapte capibara was bijna vier dagen zoek, ondanks drones en zoekteams. Toen liep hij 's nachts gewoon zelf naar huis.",
  bron="Khaosod English, 20 december 2026", url="https://www.khaosodenglish.com/life/2026/12/20/missing-pai-capybara-walks-home-after-nearly-four-days/")
z(nr="005-B", techniek="Zoek 'm", plaats="Vosshattan", kop="Vos op de vlucht", vraag="Waar verstopt de vos zich?",
  ballon="Roekoe. Geen hond, geen kat.", ballon2="Roekoe. Half achter een boom.", vraag2="Daar zit hij.",
  maak=lambda o: d.zoek(SEED_B, doel="1f98a", lijkt=("1f415", "1f408", "1f43f"), opl=o, zicht=(.38, .50)), held="1f98a",
  echt_plaats="Manhattan, New York (VS)", nieuws="Midden in Manhattan dook een zeldzame rode vos op. Hij ontweek taxi's en werd later veilig gevangen en overgedragen aan natuurbeheer.",
  bron="ABC7 New York, 14 december 2026", url="https://abc7ny.com/story/rare-red-fox-sightings-surprise-upper-west-side-residents/20162440/")
z(nr="005-C", techniek="Ooggetuige", plaats="Santavidence", kop="Reuzenkerstman weg", soort="getuige", seed=None, held="1f385",
  echt_plaats="East Providence (VS)", nieuws="Bij een restaurant is een opblaaskerstman van bijna vier meter gestolen. De camera zag drie mensen ermee wegrennen. Hij is nog niet terug.",
  bron="Boston 25 News, 15 december 2026", url="https://www.boston25news.com/news/local/holiday-heist-12-foot-inflatable-santa-stolen-rhode-island-restaurant/SZRQSTMQ6VH2NDUCRPOPWYQ7ZY/")
z(nr="005-D", techniek="Kraak de code", plaats="Hoofdrome", kop="Beeld weer compleet", vraag="Wat kreeg het beeld terug?",
  ballon="Roekoe. Gebruik de sleutel.", ballon2="Roekoe. Past zonder lijm.", vraag2="H-O-O-F-D: haar hoofd.",
  maak=lambda o: museumcode(SEED_D, o), held="1f3db",
  echt_plaats="Rome (Italië)", nieuws="Een Romeins beeldje stond ruim 130 jaar zonder hoofd in een museum. Archeologen vonden het hoofd bij een opgraving, en het past precies.",
  bron="Greek Reporter, 19 december 2026", url="https://greekreporter.com/2026/12/19/roman-statue-reunited-missing-head/")
z(nr="005-E", techniek="Wie woont waar?", plaats="Zaagbeers", kop="Kerstboom omgezaagd", vraag="In welk huis ligt de zaag?",
  ballon="Roekoe. Alle tips kloppen.", ballon2="Roekoe. Zaag gevonden.", vraag2="Huis 2, bij de vos.",
  maak=lambda o: t.wiewoont(SEED_E, dingen=("1fa9a", "1f384", "1f9e3", "1f3ee"), opl=o), held="1f384",
  echt_plaats="Middelbeers (Brabant)", nieuws="Op het dorpsplein wordt de kerstboom al zo'n veertig jaar elk jaar omgezaagd, als traditie. Wie zaagt, moet eerst geld aan een goed doel geven. Daarna gaat de boom weer rechtop.",
  bron="Omroep Brabant, 16 december 2026", url="https://www.omroepbrabant.nl/nieuws/6039042/op-dit-dorpsplein-wordt-de-kerstboom-steeds-weer-omgezaagd-traditie")
SEED_A, SEED_B, SEED_C, SEED_D, SEED_E = 21, 5, 11, 3, 8
L[2]["seed"] = SEED_C

if __name__ == "__main__":
    tmp = HIER / "_render"
    for r in asyncio.run(d.render(str(tmp), L, None)): print(r)
    for zz in L:
        letter = zz["nr"][-1].lower(); doel = HIER / letter
        shutil.rmtree(doel, ignore_errors=True); doel.mkdir()
        for f in sorted(tmp.glob(f"{zz['nr']}-*.jpg")):
            f.rename(doel / f.name.replace(zz["nr"] + "-", ""))
        info = {k: zz[k] for k in ("techniek", "plaats", "kop", "echt_plaats", "nieuws", "bron", "url")}
        if zz.get("soort") == "getuige":
            _, extra = d.getuige(zz["seed"], "vraag"); info["vraag"] = extra["vraag"]
        else:
            info["vraag"] = zz["vraag"]; _, extra = zz["maak"](False)
        info["controle"] = {k: (list(v) if isinstance(v, tuple) else v) for k, v in extra.items() if k not in ("indeling", "doel")}
        json.dump(info, open(doel / "info.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    shutil.rmtree(tmp)
