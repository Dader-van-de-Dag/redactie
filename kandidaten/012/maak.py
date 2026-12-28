"""Tien versies voor editie 012 (ma 28-12-2026), tien soorten die gisteren niet in de keuze zaten.
Nieuw: eenden() = 56 badeendjes die beide kanten op kijken, precies één mist zijn vleugel; stammen() = Onderop met boomstammen.
Gebruik: python3 kandidaten/012/maak.py  (alles)  of  maak.py c f  (alleen die versies)"""
import pathlib, random, sys
HIER = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HIER.parent.parent / ".claude/skills/dagkrant/scripts"))
import bouw, duif2 as d, duif3 as t, duif4 as v
L = []
VLEUGEL = '<path d="M30 54 C40 62 54 62 60 52" fill="none"/>'
HOUT = ["#EE7A1F", "#8A5A3C", "#A9774B", "#6B4A2E", "#C49A6C", "#7D6A55", "#B58B5A", "#9A8F80", "#5E4A3A", "#D2B48C", "#94684A"]


def eenden(seed, opl=False, kol=8, rij=7):
    """Eén is anders: 56 badeendjes, willekeurig gespiegeld (telt niet), precies één mist zijn vleugel."""
    r = random.Random(seed); doel = (r.randrange(1, rij - 1), r.randrange(1, kol - 1))
    cw, ch, s, uit = d.SW / kol, (d.SH - 16) / rij, 96, []
    for y in range(rij):
        for x in range(kol):
            raak = (y, x) == doel; cx, cy = cw * (x + .5) + r.uniform(-5, 5), 8 + ch * (y + .5) + r.uniform(-5, 5)
            uit.append(f'<div class="eend {"dim" if opl and not raak else ""}" style="left:{cx:.0f}px;top:{cy:.0f}px;width:{s}px;transform:translate(-50%,-50%) rotate({r.uniform(-7, 7):.1f}deg) scaleX({r.choice([-1, 1])})">{d.EEND.replace(VLEUGEL, "") if raak else d.EEND}</div>')
            if raak: plek = (cx, cy)
    if opl: uit.append(d.cirkel(*plek, 62, 56))
    return f'<svg class="bg" viewBox="0 0 {d.SW} {d.SH}"><rect width="{d.SW}" height="{d.SH}" fill="#BFDDE4"/></svg>' + "".join(uit), dict(
        aantal=kol * rij, plek=(doel[0] + 1, doel[1] + 1), uniek=VLEUGEL in d.EEND)


def stammen(seed, opl=False):
    oud = v.STOK; v.STOK = HOUT
    try: h, i = v.onderop(seed, opl=opl, vlak="#B9CC9A")
    finally: v.STOK = oud
    return h, dict(i, zin=i["zin"].replace("stok", "stam"))


def bakkers(seed, opl=False):
    h, i = t.wiewoont(seed, dieren=("1f43b", "1f431", "1f437", "1f989"), dingen=("oliebol", "1f95b", "1f34e", "1f9c0"), opl=opl)
    return h, i


def camera(seed, opl=False):
    h, i = d.wie(seed, opl=opl, dader_kop="1f437", alle_koppen=["1f98a", "1f436", "1f431", "1f99d", "1f430", "1f42d", "1f43a"], zwaar=True)
    return h.replace("De deurbel zag:", "De camera zag:"), i


def winkel(seed, opl=False):
    """Doolhof als platenzaak: paarse muren in plaats van een heg."""
    h, i = t.doolhof(seed, buit="1f99d", opl=opl)
    return h.replace('fill="#9CC27A"', 'fill="#B79AC8"').replace('fill="#F4EFD8"', 'fill="#F7EBD3"').replace('stroke="#2F5A2A"', 'stroke="#5B3B73"'), i


def boomkat(seed, opl=False):
    """Zoek 'm in een bos vol kerstbomen."""
    h, i = d.zoek(seed, doel="1f408", lijkt=("1f415", "1f43f", "1f99d"), opl=opl, zicht=(.10, .20))
    return h.replace("/1f332.svg", "/1f384.svg"), i


def asiel(seed, opl=False):
    h, i = t.sudoku(seed, items=["1f408", "1f415", "1f381", "1f9b4", "1f384", "1f9f8"], opl=opl, max_vast=10, min_kand=4)
    return h.replace('fill="#D9C9A6"', 'fill="#C9DDCB"'), i


def z(letter, techniek, plaats, kop, vraag, ballon, maak, seed, vraag2, **k):
    """vraag2 mag {a} (het antwoord) bevatten."""
    i = maak(seed, False)[1]
    L.append(dict(dict(nr=f"012-{letter}", techniek=techniek, plaats=plaats, kop=kop, vraag=vraag, ballon=ballon,
                       maak=lambda o: maak(seed, o), vraag2=vraag2.format(a=i.get("antwoord"))), **k))


ASIEL = dict(bron="Omroep Brabant, 24 december 2026",
             url="https://www.omroepbrabant.nl/nieuws/6040888/kerst-in-het-asiel-deze-dieren-krijgen-ook-cadeaus-onder-de-boom")
z("A", "Wie woont waar?", "Oliebolleek", "De beste oliebol", "In welk huis ligt de oliebol?", "Roekoe. Eén dier en één ding per huis.",
  bakkers, 10, "Huis {a}. Daar ligt de oliebol.", ballon2="Roekoe. Nog warm ook.", held="oliebol", echt_plaats="Leek (Groningen)",
  nieuws="Een kraam in Leek bakt de beste oliebol van Groningen. Vandaag, 28 december, hoort Nederland welke van de twaalf provinciewinnaars de landelijke titel krijgt.",
  bron="InfoLeek, 24 december 2026", url="https://www.infoleek.nl/116437/2026/12/24/dubbel-feest-voor-oliebollenkraam-dauphin-veeke-in-leek-10-jarig-jubileum-en-provinciale-titel-voor-beste-oliebol/")
z("B", "Onderop", "Stamdorst", "Oranje boomstam", "Welke stam ligt helemaal onderop?", "Roekoe. Oranje leidt af.",
  stammen, 3, "Stam {a} ligt overal onder.", ballon2="Roekoe. Ik zit liever bovenop.", held="1f333", echt_plaats="Dorst (Brabant)",
  nieuws="Een wandelaar zag in het bos een feloranje boomstam. Het is geen verf, maar een alg. Die kwam rond 2000 uit Zuid-Europa en doet levende bomen geen kwaad.",
  bron="Omroep Brabant, 27 december 2026", url="https://www.omroepbrabant.nl/nieuws/6040957/rene-ziet-een-feloranje-boomstam-in-het-bos-frans-weet-hoe-dat-komt")
z("C", "Wie was het?", "DeKerstland", "Kerstman omver", "Wie gooide de kerstman om?", "Roekoe. Streep weg wie niet past.",
  camera, 25, "Het was {a}.", held="1f385", echt_plaats="DeLand (Florida, VS)",
  nieuws="Drie jonge beren gooiden een kerstman op een tractor om. Het was al de tweede keer in ruim een week. De camera bij het huis filmde alles.",
  bron="Yahoo, 23 december 2026", url="https://www.yahoo.com/lifestyle/pets-animals/articles/surveillance-video-bears-behaving-more-234222489.html")
z("D", "Kubus", "Rendierwicken", "Pakje zonder naam", "Welke kubus vouw je hiervan?", "Roekoe. Vouw in je hoofd.",
  lambda s, o: t.kubus(s, opl=o, held="1f98c"), 7, "Kubus {a} klopt.", ballon2="Roekoe. Netjes ingepakt.", held="1f98c", echt_plaats="Wicken (Engeland)",
  nieuws="Bij een kroeg verdwenen twee rendieren uit de kerstversiering. Later kwam er een pakje zonder afzender. Er zaten twee nieuwe rendieren in. Van wie, weet niemand.",
  bron="SWNS, 24 december 2026", url="https://discover.swns.com/2026/12/secret-santa-saves-the-day-after-grinch-thieves-steal-villages-christmas-reindeer/")
z("E", "Doolhof", "Wasbeeronto", "Wasbeer in de zaak", "Door welke deur kan hij eruit?", "Roekoe. Eén gang loopt door.",
  winkel, 39, "Deur {a} is de uitgang.", ballon2="Roekoe. Bedankt voor uw bezoek.", held="1f99d", echt_plaats="Toronto (Canada)",
  nieuws="Een wasbeer wandelde een platenzaak binnen. Het personeel bracht hem rustig naar de deur en zei: bedankt voor je bezoek. Buiten hielp de politie hem verder.",
  bron="IBTimes UK, 15 december 2026", url="https://www.ibtimes.co.uk/toronto-raccoon-record-store-christmas-shopping-1838820")
z("F", "Eén is anders", "Eendattle", "12.209 badeendjes", "Welk eendje mist zijn vleugel?", "Roekoe. Kijkrichting telt niet.",
  eenden, 5, "Deze heeft geen vleugel.", ballon2="Roekoe. Die van mij zitten vast.", held="svg:" + d.EEND, echt_plaats="Seattle (VS)",
  nieuws="Een vrouw heeft 12.209 badeendjes en breekt haar eigen wereldrecord. In 1996 kocht ze er een paar voor de badkamer. Bij zeven wilde ze eigenlijk stoppen.",
  bron="Guinness World Records, 16 december 2026", url="https://www.guinnessworldrecords.com/news/2026/12/american-collector-breaks-her-own-rubber-duck-record-with-12000-items-in-quack-stack")
z("G", "Sudoku", "Blafda", "Cadeaus in het asiel", "Wat hoort op het vraagteken?", "Roekoe. Elk ding één keer per rij, kolom en blok.",
  asiel, 6, "Antwoord {a} past als enige.", ballon2="Roekoe. Geen kruimels bij.", held="1f415", echt_plaats="Breda (Brabant)",
  nieuws="Dieren in het asiel krijgen ook kerstcadeaus. Een vrouw zette een doos neer in de kapsalon waar ze werkt. Haar auto zat daarna vol spullen voor de dieren.", **ASIEL)
z("H", "Beeldcode", "Flesbree", "Fles onder de boom", "Waar lag de fles precies?", "Roekoe. Raad eerst de plaatjes.",
  lambda s, o: t.beeldcode(s, woord="WORTELS", beelden=(("2601", "WOLK"), ("1f680", "RAKET"), ("1f9c0", "KAAS")), kop="Gevonden!", sub="de fles lag tussen de",
                           symbolen=("1f333", "1f341", "1f342", "1f344", "1f330", "1f43f", "1f451", "1f426", "1f56f", "1f511"), opl=o), 4, "W-O-R-T-E-L-S: tussen de wortels.",
  ballon2="Roekoe. Alleen de brief is op.", held="1f333", echt_plaats="Maasbree (Limburg)",
  nieuws="Onder de oude Wilhelminaboom uit 1898 zou iets begraven zijn, zei het dorp altijd. Het klopt: tussen de wortels lag een bruine fles. Wat erin zat, is bijna vergaan.",
  bron="Gemeente Peel en Maas, 7 december 2026", url="https://www.peelenmaas.nl/nieuws/2026/12/07/het-geheim-onder-de-wilhelminaboom")
z("I", "Zoek 'm", "Katmond", "Kat in de kerstboom", "Waar zit de kat?", "Roekoe. Een hond telt niet.",
  boomkat, 26, "Daar zit hij.", ballon2="Roekoe. Ik blijf uit de buurt.", held="1f408", echt_plaats="Helmond (Brabant)",
  nieuws="In het asiel staat een kerstboom, en dat weten de katten Mars en Skittles ook. Ze klimmen er hoog in. Ook andere asieldieren in Brabant kregen iets lekkers of speelgoed.", **ASIEL)
z("J", "Patroon", "Slurinda", "Olifant op sleeptouw", "Wat hoort op het vraagteken?", "Roekoe. Let op drie dingen.",
  lambda s, o: v.patroon(s, items=("1f418", "1f6a4", "1f30a"), opl=o), 9, "Vak {a} klopt.", held="1f418", echt_plaats="Kirinda (Sri Lanka)",
  nieuws="Een olifant was te ver de zee in geraakt. Duikers van de marine sleepten hem met een rubberboot naar de kant. Dat duurde bijna een uur.",
  bron="The Peninsula, 27 december 2026", url="https://thepeninsulaqatar.com/article/27/12/2026/sri-lankan-navy-rescues-elephant-from-drowning-off-kirinda-coast")
if __name__ == "__main__":
    sys.exit(0 if bouw.bouw(HIER, L) else 1)
