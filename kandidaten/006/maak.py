"""Vijf opties voor editie 006 (di 22-12-2026), elk een andere speurtechniek, zwaarste niveau.
Alle vijf technieken zaten gisteravond niet in de vijf: Volg de draad, Schaduwspel, Wie was het?, Reken mee, Sudoku.
Gebruik: python3 kandidaten/006/maak.py  (vanuit de repo-root)"""
import asyncio, json, pathlib, shutil, sys
HIER = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HIER.parent.parent / ".claude/skills/dagkrant/scripts"))
import duif2 as d
import duif3 as t
d.varianten = lambda z: []
for regel in open(HIER.parent.parent / ".claude/skills/dagkrant/scripts/_maten.txt"):
    c, sx, sy, kx, ky = regel.replace("(", "").replace(")", "").replace(",", "").split()
    d.FIGUUR[c] = dict(kruin=(float(kx), float(ky)), staart=(float(sx) - .03, float(sy)))
L = []
def z(**k): L.append(dict(k, dag=1, sterk=3))

VOETBAL = ["26bd", "1f3c6", "1f9e4", "1f945", "1f455", "1f6a9"]


def schaduw_lucht(seed, opl):
    """Schaduwspel boven een vliegveld bij avond in plaats van het tankstation."""
    h, info = d.schaduw(seed, opl=opl, doel="1f986", ander="1f426")
    h = h.replace('fill="#E9B44C"', 'fill="#2B3F5C"').replace('fill="#F7E3A6"', 'fill="#F4E9C8"').replace('fill="#B9A27A"', 'fill="#5E6B7A"')
    h = h.replace("/26fd.svg", "/2708.svg")
    return h, info


z(nr="006-A", techniek="Volg de draad", plaats="Klim-Elum", kop="Chimp over het hek", vraag="Welk pad brengt de aap thuis?",
  ballon="Roekoe. Volg het pad, niet de weg.", ballon2="Roekoe. Netjes teruggelopen.", vraag2="Dit pad leidt naar huis.",
  maak=lambda o: d.draad(SEED_A, opl=o, andere=("1f332", "1f697"), spook="1f412", kr=(4, 6)), held="1f412",
  echt_plaats="Cle Elum, Washington (VS)", nieuws="Een jonge chimpansee klom in een opvang over twee elektrische hekken van bijna vier meter en stak een snelweg over. Daarna liep hij met een verzorger gewoon terug.",
  bron="UPI, 21 december 2026", url="https://www.upi.com/Odd_News/2026/12/21/escaped-chimp-chimpanzee-sanctaury-northwest-washington/2581797862531")
z(nr="006-B", techniek="Schaduwspel", plaats="Schimcago", kop="Ding in de lucht", vraag="Welke schaduw is precies de eend?",
  ballon="Roekoe. Kijk naar staart en kop.", ballon2="Roekoe. Gewoon een collega.", vraag2="Deze schaduw past precies.",
  maak=lambda o: schaduw_lucht(SEED_B, o), held="1f986",
  echt_plaats="Chicago (VS)", nieuws="Piloten zagen vlak voor de landing op Midway een 'vrij groot' ding in hun landingslichten. De toren zag niets, de radar ook niet. Wat het was, weet niemand.",
  bron="UPI, 18 december 2026", url="https://www.upi.com/Odd_News/2026/12/18/chicago-midway-airport-mysterious-object/1901797613937/")
z(nr="006-C", techniek="Wie was het?", plaats="Dennendrum", kop="Kerstboom ontvoerd", vraag="Wie nam de kerstboom mee?",
  ballon="Roekoe. Streep weg wie niet past.",
  maak=lambda o: d.wie(SEED_C, opl=o, dader_kop="1f98a", zwaar=True), held="1f384",
  echt_plaats="Dundrum (Noord-Ierland)", nieuws="Uit de hoofdstraat verdween 's nachts de kerstboom van het dorp, ruim drie meter hoog. Een dag later lag hij 27 kilometer verderop, flink beschadigd. Het dorp kreeg snel een nieuwe.",
  bron="Euro Weekly News, 17 december 2026", url="https://euroweeklynews.com/2026/12/17/real-life-grinch-steals-village-christmas-tree-but-locals-refuse-to-let-thieves-ruin-festive-celebrations/")
z(nr="006-D", techniek="Reken mee", plaats="Plee's Summit", kop="Kerstplee", vraag="Wat hoort op het vraagteken?",
  ballon="Roekoe. Tel elke tegel goed.", ballon2="Roekoe. 20 + 8 × 6 = 68.", vraag2="68! Tel per tegel, keer gaat vóór plus.",
  maak=lambda o: t.reken(SEED_D, items=("1f6bd", "1f96b", "1f95c"), opl=o), held="1f6bd",
  echt_plaats="Lee's Summit, Missouri (VS)", nieuws="Een achtergelaten bouwplee werd in 2017 versierd met lampjes. Nu is de 'Magic Potty' een kersttraditie: bezoekers doen er blikken eten in een ton voor de voedselbank.",
  bron="UPI, 21 december 2026", url="https://www.upi.com/Odd_News/2026/12/21/lees-summit-missouri-magic-potty/6381797873163")
z(nr="006-E", techniek="Sudoku", plaats="Bestip", kop="Middenstip gepikt", vraag="Wat hoort op het vraagteken?",
  ballon="Roekoe. Elk ding één keer per rij, kolom en blok.", ballon2="Roekoe. Netjes teruggebracht.", vraag2="D: het doel.",
  maak=lambda o: t.sudoku(SEED_E, items=VOETBAL, opl=o), held="26bd",
  echt_plaats="Best (Brabant)", nieuws="Voetballers namen de middenstip van hun aartsrivaal mee. De volgende dag brachten ze hem zelf naar het politiebureau.",
  bron="Omroep Brabant, 6 december 2026", url="https://www.omroepbrabant.nl/nieuws/6037606/kater-komt-later-spelers-melden-zich-op-bureau-met-middenstip-aartsrivaal")
SEED_A, SEED_B, SEED_C, SEED_D, SEED_E = 7, 3, 12, 4, 9

if __name__ == "__main__":
    tmp = HIER / "_render"
    for r in asyncio.run(d.render(str(tmp), L, None)): print(r)
    for zz in L:
        letter = zz["nr"][-1].lower(); doel = HIER / letter
        shutil.rmtree(doel, ignore_errors=True); doel.mkdir()
        for f in sorted(tmp.glob(f"{zz['nr']}-*.jpg")):
            f.rename(doel / f.name.replace(zz["nr"] + "-", ""))
        info = {k: zz[k] for k in ("techniek", "plaats", "kop", "echt_plaats", "nieuws", "bron", "url")}
        info["vraag"] = zz["vraag"]; _, extra = zz["maak"](False)
        info["controle"] = {k: (list(v) if isinstance(v, tuple) else v) for k, v in extra.items() if k not in ("indeling", "doel")}
        json.dump(info, open(doel / "info.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    shutil.rmtree(tmp)
