"""Vijf opties voor editie 003 (za 19-12-2026), elk een andere speurtechniek, zwaarste niveau.
Gebruik: python3 kandidaten/003/maak.py  (vanuit de repo-root)"""
import asyncio, json, pathlib, sys
HIER = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HIER.parent.parent / ".claude/skills/dagkrant/scripts"))
import duif2 as d
for regel in open(HIER.parent.parent / ".claude/skills/dagkrant/scripts/_maten.txt"):
    c, sx, sy, kx, ky = regel.replace("(", "").replace(")", "").replace(",", "").split()
    d.FIGUUR[c] = dict(kruin=(float(kx), float(ky)), staart=(float(sx) - .03, float(sy)))
ZW = dict(kr=(7, 9), ys=[d.SH - 178, 495, 395, 295, 196], hoek=18)
L = []
def z(**k): L.append(dict(k, dag=5, sterk=3))
z(nr="003-A", techniek="Kraak de code", plaats="Bestip", kop="Middenstip ontvoerd", vraag="Wie liet dit kaartje achter?",
  ballon="Roekoe. Gebruik de sleutel.", ballon2="Roekoe. De aartsrivaal!", vraag2="R-I-V-A-A-L: de rivaal.",
  maak=lambda o: d.code(31, woord="RIVAAL", afleiders="OSTBKE", opl=o), held="1f45f",
  echt_plaats="Best (Brabant)", nieuws="Voetballers namen de middenstip van hun aartsrivaal mee en brachten hem de dag erna zelf naar de politie.",
  bron="Omroep Brabant, 6 december 2026", url="https://www.omroepbrabant.nl/nieuws/6037606/kater-komt-later-spelers-melden-zich-op-bureau-met-middenstip-aartsrivaal")
z(nr="003-B", techniek="Wie was het?", plaats="Rendinnen", kop="Rendier ontvoerd", vraag="Wie nam het rendier mee?",
  ballon="Roekoe. Streep weg wie niet past.", maak=lambda o: d.wie(23, opl=o, dader_kop="1f43b", zwaar=True), held="1f98c",
  echt_plaats="Schinnen (Limburg)", nieuws="Rond middernacht is een verlicht rendier uit een voortuin gestolen. De camera zag het gebeuren.",
  bron="ZO-NWS, 9 december 2026", url="https://zo-nws.nl/verlicht-rendier-uit-voortuin-gestolen-schinnen")
z(nr="003-C", techniek="Volg de draad", plaats="Balgeijk", kop="Kerstboom op de loop", vraag="Welke slinger gaat naar de boom?",
  ballon="Roekoe. Volg het spoor.", ballon2="Roekoe. Wat een knoop!", maak=lambda o: d.draad(41, opl=o, spook="1f384", andere=("1f381", "26c4"), **ZW), held="1f384",
  echt_plaats="Bergeijk (Brabant)", nieuws="Uit de hal van een seniorenflat verdween de kerstboom. Een spoor van ballen en slingers verraadde de route.",
  bron="Omroep Brabant, 14 december 2021", url="https://www.omroepbrabant.nl/nieuws/4006546/kerstboom-gestolen-uit-flat-spoor-van-ballen-en-slingers-bleef-achter")
z(nr="003-D", techniek="Zoek 'm", plaats="Lichtaska", kop="Eland vol lampjes", vraag="Waar is de eland?",
  ballon="Roekoe. Ik zie 'm al.", ballon2="Roekoe. Tussen de dennen!", vraag2="Daar staat hij.",
  maak=lambda o: d.zoek(57, doel="1face", lijkt=("1f98c", "1f407", "1f43f", "1f415", "1f410", "1f402"), zicht=(.15, .30), opl=o), held="1face",
  echt_plaats="Alaska (VS)", nieuws="Twee elanden vochten in een voortuin. Eén liep daarna weg met kerstlampjes om zijn gewei.",
  bron="UPI, 16 december 2026", url="https://www.upi.com/Odd_News/2026/12/16/alaska-moose-fight-christmas-lights/2951797442465")
z(nr="003-E", techniek="Ooggetuige", plaats="Stephulst", kop="Kerstboom gestolen", soort="getuige", seed=6, held="1f384",
  echt_plaats="Houthulst (België)", nieuws="Een dief reed 's nachts op een step weg met de kerstboom van een zorgcentrum. Een man uit de Ardennen gaf een nieuwe.",
  bron="VRT NWS, 10 december 2026", url="https://www.vrt.be/vrtnws/nl/2026/12/10/na-kerstboomdiefstal-in-houthulst-krijgt-woonzorgcentrum-een-nie")
d.varianten = lambda z: []
d.getuige.__defaults__ = ("kijk", "1f384", "1f99d")  # buit = kerstboom
orig = d.paginas_van
def zonder_woord(zz, w):  # getuige gebruikt geen weekwoord
    return orig(zz, None)
d.paginas_van = zonder_woord
if __name__ == "__main__":
    import shutil
    tmp = HIER / "_render"
    for r in asyncio.run(d.render(str(tmp), L, None)): print(r)
    for zz in L:
        letter = zz["nr"][-1].lower(); doel = HIER / letter
        shutil.rmtree(doel, ignore_errors=True); doel.mkdir()
        for f in sorted(tmp.glob(f"{zz['nr']}-*.jpg")):
            f.rename(doel / f.name.replace(zz["nr"] + "-", ""))
        info = {k: zz[k] for k in ("techniek", "plaats", "kop", "echt_plaats", "nieuws", "bron", "url") if k in zz}
        info["vraag"] = zz.get("vraag", "Ooggetuige: kijk 5 tellen, beantwoord dan de vraag.")
        json.dump(info, open(doel / "info.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    shutil.rmtree(tmp)
