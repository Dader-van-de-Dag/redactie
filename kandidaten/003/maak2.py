"""Vijf extra opties F-J voor editie 003 (za 19-12-2026): vijf nieuwe speurtechnieken (duif3.py), zwaarste niveau.
Gebruik: python3 kandidaten/003/maak2.py  (vanuit de repo-root)"""
import asyncio, json, pathlib, shutil, sys
HIER = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HIER.parent.parent / ".claude/skills/dagkrant/scripts"))
import duif2 as d
import duif3 as t
d.varianten = lambda z: []
L = []
def z(**k): L.append(dict(k, dag=5, sterk=3))

BOEKEN = ["1f4d5", "1f4d7", "1f4d8", "1f4d9", "1f453", "1f516"]
GARAGE = ["1f697", "1f699", "1f527", "1f528", "1f6de", "1f6e2", "1f9f0", "26fd", "1f6fb", "1f9e4"]

z(nr="003-F", techniek="Reken mee", plaats="Stierborough", kop="Stier op de loop", vraag="Wat hoort op het vraagteken?",
  ballon="Roekoe. Kijk twee keer.", vraag2="96! Tel per tegel, en keer gaat vóór plus.", ballon2="Roekoe. 6 + 15 × 6 = 96.",
  maak=lambda o: t.reken(1, items=("1f402", "1f920", "1f33e"), opl=o), held="1f402",
  echt_plaats="Middleborough (VS)", nieuws="Een stier van 450 kilo ontsnapte uit een rodeo-arena en zwierf drie dagen rond. Zijn baas ving hem met een lasso.",
  bron="NBC Boston, 16 december 2026", url="https://www.nbcboston.com/news/local/runaway-bull-wrangled-in-rochester-days-after-escape-in-middleborough/4065303/")
z(nr="003-G", techniek="Doolhof", plaats="Robbenwood", kop="Zeeleeuw op de bank", vraag="Welke ingang leidt naar de bank?",
  ballon="Roekoe. Hij nam de lange weg.", ballon2="Roekoe. Lekker liggen, hè?", vraag2="Ingang B, de lange weg.",
  maak=lambda o: t.doolhof(11, buit="1f6cb", opl=o), held="1f9ad",
  echt_plaats="Brentwood (VS)", nieuws="Een zeeleeuw van 150 kilo liep 's nachts over een snelweg, kilometers van het water. Agenten loodsten hem naar een tuin, waar hij op een bank ging liggen.",
  bron="SFGATE, 18 december 2026", url="https://www.yahoo.com/news/articles/unbothered-330-pound-sea-lion-022634399.html")
z(nr="003-H", techniek="Sudoku", plaats="Leesturner", kop="Boek 19 jaar te laat", vraag="Wat hoort op het vraagteken?",
  ballon="Roekoe. Elk ding één keer per rij, kolom en blok.", ballon2="Roekoe. Netjes teruggezet.", vraag2="F: de bladwijzer.",
  maak=lambda o: t.sudoku(18, items=BOEKEN, opl=o), held="1f4da",
  echt_plaats="Turner (VS)", nieuws="Een lezeres bracht een bibliotheekboek terug dat in 2007 al terug moest. Ze wilde boete betalen, maar die rekent de bibliotheek niet.",
  bron="UPI, 17 december 2026", url="https://www.upi.com/Odd_News/2026/12/17/turner-public-library-overdue/9971797529687")
z(nr="003-I", techniek="Wie woont waar?", plaats="Harthaps", kop="Hart van de sokkel", vraag="In welk huis ligt het hart?",
  ballon="Roekoe. Alle zes tips kloppen.", ballon2="Roekoe. Hart gevonden!", vraag2="Huis 4, bij de vos.",
  maak=lambda o: t.wiewoont(26, dingen=("2764", "1f6f7", "1f9e3", "1f3ee"), opl=o), held="2764",
  echt_plaats="Haps (Brabant)", nieuws="Uit een park verdween 's nachts een keramisch vredesbeeld van zijn sokkel. Niet duur, wel dierbaar: het dorp hoopt dat het gewoon terugkomt.",
  bron="Kliknieuws De Maasdriehoek, 15 december 2026", url="https://www.kliknieuwsdemaasdriehoek.nl/nieuws/algemeen/260506/kunstwerk-oerend-hart-gestolen-uit-park-haps")
z(nr="003-J", techniek="Welk stukje past?", plaats="Tielt-Slinge", kop="Slang in de motor", vraag="Welk stukje past in het gat?",
  ballon="Roekoe. Eén past precies.", ballon2="Roekoe. Sssst, gevonden.", vraag2="Stukje D past overal.",
  maak=lambda o: t.stukje(SEED_J, decor=GARAGE, held="1f40d", achter="#DCE3E8", opl=o), held="1f40d",
  echt_plaats="Tielt-Winge (België)", nieuws="Een garagist vond een korenslang onder de motorkap van een klantenauto. Het dier zocht waarschijnlijk warmte en is opgehaald door een dierenopvang.",
  bron="Leuven Actueel, 16 december 2026", url="https://www.leuvenactueel.be/dieren/dieren/58409/korenslang-die-onder-motorkap-van-auto-werd-gevonden-in-tielt-winge-opgehaald-door-animal-rescue-service-qvf3ae")
SEED_J = 7

if __name__ == "__main__":
    tmp = HIER / "_render"
    for r in asyncio.run(d.render(str(tmp), L, None)): print(r)
    for zz in L:
        letter = zz["nr"][-1].lower(); doel = HIER / letter
        shutil.rmtree(doel, ignore_errors=True); doel.mkdir()
        for f in sorted(tmp.glob(f"{zz['nr']}-*.jpg")):
            f.rename(doel / f.name.replace(zz["nr"] + "-", ""))
        info = {k: zz[k] for k in ("techniek", "plaats", "kop", "vraag", "echt_plaats", "nieuws", "bron", "url")}
        _, extra = zz["maak"](False)
        info["controle"] = {k: (list(v) if isinstance(v, tuple) else v) for k, v in extra.items() if k not in ("indeling",)}
        json.dump(info, open(doel / "info.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    shutil.rmtree(tmp)
