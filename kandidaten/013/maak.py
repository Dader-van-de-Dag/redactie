"""Tien versies voor editie 013 (di 29-12-2026), tien soorten die gisteren niet in de keuze zaten.
Nieuw: lijn() = Volg de draad overdag boven een vijver; dolfijn() = zes gedraaide dolfijnschaduwen;
halvesleutel() = Kraak de code waarbij twee letters in de sleutel ontbreken.
Gebruik: python3 kandidaten/013/maak.py  (alles)  of  maak.py c f  (alleen die versies)"""
import pathlib, random, re, sys
HIER = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HIER.parent.parent / ".claude/skills/dagkrant/scripts"))
import bouw, duif2 as d, duif4 as v
L = []
MID = '<b style="bottom:22px">{}</b></div>'
WINKEL = ["1f332", "2b50", "1f514", "1f451", "1f330", "1f341", "1f344", "1f3b8", "1f36a", "1f345"]
# plekken van een hap in de dolfijn (deel van de maat, vanaf het midden) en hoe groot die hap is
HAP = {"snuit": (-.46, .05, .17), "rugvin": (.43, -.47, .24), "borstvin": (.08, .20, .13), "staart": (-.09, .48, .19)}


def lijn(seed, opl=False):
    """Volg de draad met vislijn boven een vijver, overdag. Het goede touw kruist het vaakst."""
    oud = d.NACHT, d.sneeuw
    d.NACHT, d.sneeuw = "#3F7F93", lambda *a: ""
    try: h, i = d.draad(seed, opl=opl, andere=("1f333", "1f986"), spook="1f985", kr=(7, 9), ys=[d.SH - 178, 495, 395, 295, 196], hoek=18)
    finally: d.NACHT, d.sneeuw = oud
    h = h.replace("<i></i><i></i>", "").replace('fill="#F4E3A1"', 'fill="none" stroke-opacity="0"').replace('<circle cx="352" cy="52" r="29"', '<circle cx="352" cy="52" r="0"')
    h = h.replace("<b>A</b></div>", MID.format("A")).replace("<b>B</b></div>", MID.format("B")).replace("<b>C</b></div>", MID.format("C"))
    if opl:  # op de oplossing hangt de vogel er echt
        x = int(re.search(r'class="leeg goed" style="left:(\d+)px', h).group(1))
        h = re.sub(r'(<div class="leeg goed"[^>]*>).*?</b></div>', r"\1</div>", h, flags=re.S) + d.emo("1f985", x, 92, 132)
    return h.replace(f'V{d.SH} H0Z" fill="{d.WIT}"', f'V{d.SH} H0Z" fill="#8FB56B"'), i


def dolfijn(seed, opl=False, doel="1f42c"):
    """Zwaar schaduwspel: één schaduw klopt, één is gespiegeld, vier missen een stukje. Alles is gedraaid."""
    r = random.Random(seed)
    opties = ["goed", "spiegel"] + list(HAP); r.shuffle(opties)
    hoeken = r.sample([0, 60, 120, 180, 240, 300], 6)
    S, B, H, kaarten = 164, 206, 322, []
    for i, (w, hk) in enumerate(zip(opties, hoeken)):
        fig = d.emo(doel, S / 2, S / 2, S, ink=0, flip=(w == "spiegel"), style="filter:brightness(0);")
        if w in HAP:
            hx, hy, m = HAP[w]; m *= S
            fig += f'<i class="hap" style="left:{S / 2 + hx * S:.0f}px;top:{S / 2 + hy * S:.0f}px;width:{m:.0f}px;height:{m:.0f}px;margin:-{m / 2:.0f}px 0 0 -{m / 2:.0f}px"></i>'
        cls = "schim" + ((" goed" if w == "goed" else " fout") if opl else "")
        kaarten.append(f'<div class="{cls}" style="width:{B}px;height:{H - 40}px"><div class="binnen"><div style="position:absolute;left:{(B - 12 - S) / 2:.0f}px;top:32px;width:{S}px;height:{S}px;transform:rotate({hk}deg) scale(.92)">{fig}</div></div><b class="letter">{"ABCDEF"[i]}</b></div>')
    golf = lambda y, k: f'<path d="M0 {y} Q40 {y - 34} 80 {y} T160 {y} T240 {y} T320 {y} T400 {y} T480 {y} T560 {y} T640 {y} T720 {y} T800 {y} T880 {y} T960 {y} T1040 {y} V{d.SH} H0Z" fill="{k}" stroke="{d.INK}" stroke-width="4"/>'
    bg = (f'<svg class="bg" viewBox="0 0 {d.SW} {d.SH}"><rect width="{d.SW}" height="{d.SH}" fill="#F3D9A4"/><circle cx="66" cy="68" r="38" fill="#F4C430" stroke="{d.INK}" stroke-width="4"/>'
          + golf(500, "#4F9FB8") + golf(600, "#3A839C") + "</svg>")
    rooster = f'<div style="position:absolute;right:16px;top:20px;width:642px;display:grid;grid-template-columns:repeat(3,{B}px);gap:62px 12px">{"".join(kaarten)}</div>'
    return bg + d.emo(doel, 160, 370, 240) + rooster, dict(antwoord="ABCDEF"[opties.index("goed")], uniek=opties.count("goed") == 1 and len(set(opties)) == 6,
                                                            soorten=dict(zip("ABCDEF", opties)), hoeken=hoeken, zin="de rest mist iets of is gespiegeld")


def halvesleutel(seed, opl=False, woord="LAKENS", weg="KS"):
    """Kraak de code, maar twee letters van het woord zijn uit de sleutel gevallen: die moet je zelf bedenken."""
    oud = d.SYMBOLEN; d.SYMBOLEN = WINKEL
    try: h, i = d.code(seed, woord=woord, afleiders="OT", opl=opl)
    finally: d.SYMBOLEN = oud
    h = h.replace("Fijne dagen!", "59 jaar te laat").replace("groetjes van", "hier verkopen wij nu").replace("/1f54a.svg", "/1f48c.svg")
    h = h.replace('<p class="groet">', '<p class="groet" style="font-size:66px;margin-right:110px">')
    if not opl:
        for c in weg: h = h.replace(f"<i>=</i><b>{c}</b>", f'<i>=</i><b style="color:{d.ROOD}">?</b>')
    return h, dict(i, weggelaten=weg)


def z(letter, techniek, plaats, kop, vraag, ballon, maak, seed, vraag2, **k):
    """vraag2 mag {a} (het antwoord) bevatten."""
    i = maak(seed, False)[1]
    L.append(dict(dict(nr=f"013-{letter}", techniek=techniek, plaats=plaats, kop=kop, vraag=vraag, ballon=ballon,
                       maak=lambda o: maak(seed, o), vraag2=vraag2.format(a=i.get("antwoord"))), **k))


BUIZERD = dict(bron="Omroep Brabant, 28 december 2026", echt_plaats="Tilburg (Brabant)", held="1f985",
               url="https://www.omroepbrabant.nl/nieuws/6041206/buizerd-bungelt-aan-visdraad-brandweer-schiet-te-hulp")
z("A", "Volg de draad", "Draadburg", "Vogel aan de lijn", "Welke lijn zit aan de vogel vast?", "Roekoe. Ik vis zelf nooit.",
  lijn, 3, "Lijn {a} zit aan de vogel vast.", ballon2="Roekoe. Los! Vliegen maar.",
  alt="Drie vislijnen lopen kronkelend door elkaar boven een vijver. Onderaan staan de letters A, B en C, bovenaan een boom, een eend en een lege plek voor de vogel.",
  nieuws="Een buizerd hing met één vleugel aan een vislijn boven een vijver. Een brandweerman stapte het water in en zaagde de lijn door. De vogel zwom zelf naar de kant.", **BUIZERD)
z("B", "Kraak de code", "Postronto", "59 jaar onderweg", "Wat verkoopt deze winkel nu?", "Roekoe. Twee letters zijn weg. Denk zelf.",
  halvesleutel, 5, "L-A-K-E-N-S: lakens.", ballon2="Roekoe. Ik was sneller geweest.", held="1f48c", echt_plaats="Toronto (Canada)",
  alt="Een kaart met een woord van zes plaatjes. Eronder staat een sleutel van acht plaatjes met letters, maar bij twee plaatjes staat een vraagteken.",
  nieuws="Een brief met een postzegel uit 1967 kwam deze maand pas aan. Hij was voor een meubelzaak die al lang weg is. Nu zit er een winkel in beddengoed.",
  bron="UPI via Yahoo, 28 december 2026", url="https://www.yahoo.com/news/world/articles/letter-mailed-1967-finally-arrives-162233317.html")
z("C", "Weegschaal", "Kilomond", "Kat op dieet", "Hoeveel muizen houden dit recht?", "Roekoe. Alle schalen zijn in balans.",
  lambda s, o: v.weeg(s, items=("1f408", "1f407", "1f986", "1f42d"), opl=o), 4, "{a} muizen.", ballon2="Roekoe. Mij weeg je niet.", held="1f408", echt_plaats="Richmond (Virginia, VS)",
  alt="Vier weegschalen met katten, konijnen, eenden en muizen. Drie zijn in balans, op de vierde staat een vraagteken voor de muizen.",
  nieuws="Kater Patches woog ruim 18 kilo toen hij uit het asiel kwam. Nu is hij nog zo'n 8 kilo. Eerst kon hij amper lopen, nu springt hij op de meubels.",
  bron="Patch, 22 december 2026", url="https://patch.com/virginia/across-va/once-40-pound-va-cat-who-went-viral-closing-weight-loss-goal")
d.getuige.__defaults__ = ("kijk", "1f5ff", "1f99d")  # buit = een beeld
L.append(dict(nr="013-D", techniek="Ooggetuige", plaats="Beeldvossemeer", kop="Beeld komt terug", soort="getuige", seed=2, held="1f5ff", echt_plaats="Nieuw-Vossemeer (Brabant)",
  alt="Een wasbeer gaat er in de sneeuw vandoor met een stenen beeld aan een touw. Er staan een huis en een boom.",
  nieuws="Het bronzen beeld Merijntje werd in februari gestolen en nooit gevonden. Het dorp zamelde 6.000 euro in. Op 15 januari komt er een nieuw beeld te staan.",
  bron="Omroep Brabant, 28 december 2026", url="https://www.omroepbrabant.nl/nieuws/6041171/nieuw-vossemeer-krijgt-zijn-beroemdste-inwoner-weer-terug"))
z("E", "Spring mee", "Hertceville", "Hert in de super", "Welke start komt bij de deur?", "Roekoe. Spring zo ver als er staat.",
  lambda s, o: v.spring(s, buit="1f6aa", opl=o, vlak="#E9C46A"), 2, "Start {a} komt buiten.", held="1f98c", echt_plaats="Graceville (Florida, VS)",
  alt="Een veld van vijf bij zeven vakken. In elk vak staan een getal en een pijl; in het midden staat een deur. Vier vakken hebben een letter.",
  nieuws="Een hertje liep een supermarkt binnen, langs de kassa en door naar de vleeswaren. Een medewerker bracht het via de nooduitgang naar buiten. Niemand raakte gewond.",
  bron="WSFA, 22 december 2026", url="https://wsfa.com/2026/12/22/deer-runs-through-graceville-piggly-wiggly-escorted-out-by-employee")
z("F", "Schaduwspel", "Dolfijnstaston", "Dolfijn krijgt lift", "Welke schaduw is van de dolfijn?", "Roekoe. Draaien mag, spiegelen niet.",
  dolfijn, 3, "Schaduw {a} past precies.", ballon2="Roekoe. De rest mist iets.", held="1f42c", echt_plaats="Thurstaston (Engeland)",
  alt="Links zwemt een blauwe dolfijn. Rechts staan zes zwarte schaduwen, allemaal anders gedraaid.",
  nieuws="Een dolfijn lag vast op het strand. Redders tilden hem op een hovercraft en brachten hem naar dieper water. Daar lieten ze hem vrij.",
  bron="Deeside.com, 28 december 2026", url="https://deeside.com/stranded-dolphin-released-after-rescue-on-wirral-side-of-dee-estuary")
z("G", "Verstopveld", "Sleutelburg", "Sleutels in het park", "Onder welke letter ligt een sleutel?", "Roekoe. Eén letter is zeker.",
  lambda s, o: v.verstop(s, buit="1f511", opl=o), 3, "Onder {a} ligt er zeker een.", ballon2="Roekoe. Nu nog het slot.", held="1f511", echt_plaats="Tilburg (Brabant)",
  alt="Een veld van zes bij zes vakken. Cijfers vertellen hoeveel buurvakken een sleutel verstoppen. Vijf vakken hebben een letter.",
  nieuws="In een park vond de politie een hele berg spullen, waaronder sleutels en telefoons. Van de eigenaars geen spoor. Hoe alles daar kwam, weet niemand.",
  bron="Omroep Brabant, 26 december 2026", url="https://www.omroepbrabant.nl/nieuws/6040994/veel-sleutels-en-telefoons-gevonden-in-westerpark-maar-niemand-te-bekennen")
z("H", "Woordzoeker", "Vindtrecht", "Knuffel zoekt baas", "Welk woord staat er niet in?", "Roekoe. Zoek ook achterstevoren.",
  lambda s, o: v.woordzoeker(s, woorden=("OORTJES", "TELEFOON", "RUGZAK", "SLEUTEL", "LEEUW", "PINGUIN", "KONIJN", "VARKEN"), opl=o), 4, "Woord {a} is kwijt.", held="1f427", echt_plaats="Utrecht",
  alt="Een letterveld van tien bij tien met rechts acht woorden: oortjes, telefoon, rugzak, sleutel, leeuw, pinguin, konijn en varken.",
  nieuws="In treinen en op stations bleven dit jaar bijna 63.000 spullen liggen, vooral oortjes. Er was ook een trampoline bij. Vijf knuffels zochten nog hun baasje.",
  bron="NS, 7 december 2026", url="https://nieuws.ns.nl/deze-vijf-verloren-knuffels-willen-het-liefst-weer-thuis-zijn/")
z("I", "Gedraaid", "Puzzelerveld", "Wie puzzelt het snelst?", "Welk stukje is een spiegelbeeld?", "Roekoe. Draai ze in je hoofd.",
  lambda s, o: v.gedraaid(s, opl=o, kleur="#3E7CC4", vlak="#F6DFA4"), 8, "Stukje {a} is gespiegeld.", ballon2="Roekoe. De rest is alleen gedraaid.", held="1f9e9", echt_plaats="Lemelerveld (Overijssel)",
  alt="Negen blauwe hoekige puzzelstukjes met de letters A tot en met I. Ze liggen allemaal anders gedraaid.",
  nieuws="Op het dorpskampioenschap legpuzzelen streden 66 teams. De winnaars legden 1.000 stukjes in 59 minuten en 30 seconden. Hun teamnaam: PastNie.",
  bron="Sukerbiet.nl, 28 december 2026", url="https://www.sukerbiet.nl/team-pastnie-wint-tweede-lemelervelds-kampioenschap-legpuzzelen/")
z("J", "Rebus", "Tilveerburg", "Gered uit de lucht", "Welke vogel staat hier?", "Roekoe. Ik ben het niet.",
  lambda s, o: v.rebus([("1f3e0", "HUIS", "H=B S=Z"), ("1f43b", "BEER", "-BE"), ("1f415", "HOND", "-HON")], "BUIZERD", opl=o, vlak="#3F7F93"), 0, "Een buizerd!", ballon2="Roekoe. Verre familie.",
  alt="Drie plaatjes op een rij: een huis, een beer en een hond, met letters die wegvallen of veranderen. Eronder zeven lege vakjes.",
  nieuws="Wandelaars zagen een buizerd boven een vijver hangen, vast in vislijn. De brandweer zaagde hem los. Hij viel in het water, zwom naar de kant en was vrij.", **BUIZERD)
if __name__ == "__main__":
    sys.exit(0 if bouw.bouw(HIER, L) else 1)
