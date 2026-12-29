"""Tien versies voor editie 014 (wo 30-12-2026), tien soorten die gisteren niet in de keuze zaten.
Nieuw: lampjes() = 48 eekhoorns met een gekleurd kerstlampje, precies één heeft een kastanje; optocht() = Tel mee in het donker.
Gebruik: python3 kandidaten/014/maak.py  (alles)  of  maak.py c f  (alleen die versies)"""
import pathlib, random, sys
HIER = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HIER.parent.parent / ".claude/skills/dagkrant/scripts"))
import bouw, duif2 as d, duif3 as t, duif4 as v
L = []
DONKER = "sepia(1) saturate(3.2) hue-rotate(-62deg) brightness(.62)"  # donkerrood lampje: lijkt van ver op de kastanje


def lampjes(seed, opl=False, kol=8, rij=6):
    """Eén is anders: 48 eekhoorns, willekeurig gespiegeld (telt niet), elk met een lampje in een eigen kleur. Eén heeft een kastanje."""
    r = random.Random(seed); doel = (r.randrange(1, rij - 1), r.randrange(1, kol - 1))
    cw, ch, uit = d.SW / kol, d.SH / rij, []
    for y in range(rij):
        for x in range(kol):
            raak = (y, x) == doel; k = r.choice([-1, 1]); dim = "dim" if opl and not raak else ""
            cx, cy = cw * (x + .5) + r.uniform(-4, 4), ch * (y + .5) + r.uniform(-4, 4)
            kleur = "" if raak else f"{r.choice(['hue-rotate(-28deg)', 'hue-rotate(0deg)', 'hue-rotate(70deg)', 'hue-rotate(160deg)', 'hue-rotate(230deg)', DONKER, DONKER])} "
            ding = d.emo("1f330" if raak else "1f4a1", cx - k * 34, cy + 16, 46, rot=r.uniform(-20, 20) + (0 if raak else 180), cls=dim)
            uit += [d.emo("1f43f", cx + k * 10, cy, 92, flip=k < 0, cls=dim), ding.replace("filter:", "filter:" + kleur)]
            if raak: plek = (cx, cy)
    if opl: uit.append(d.cirkel(*plek, 66, 60))
    return f'<svg class="bg" viewBox="0 0 {d.SW} {d.SH}"><rect width="{d.SW}" height="{d.SH}" fill="#CFE0C3"/></svg>' + "".join(uit), dict(
        aantal=kol * rij, plek=(doel[0] + 1, doel[1] + 1), uniek="".join(uit).count("/1f330.svg") == 1, antwoord=f"rij {doel[0] + 1}, nummer {doel[1] + 1}")


def optocht(seed, opl=False):
    return v.tel(seed, doel="1f69c", lokkers=("1f69b", "1f69a", "1f699"), opl=opl, aantal=(19, 25), totaal=62, vlak="#5B7391")


def uitverkoop(seed, opl=False):
    h, i = t.sudoku(seed, items=["1f384", "1f514", "1f3e0", "1f385", "2b50", "1f381"], opl=opl, max_vast=10, min_kand=4)
    return h.replace('fill="#D9C9A6"', 'fill="#E8C7C2"'), i


def z(letter, techniek, plaats, kop, vraag, ballon, maak, seed, vraag2, **k):
    """vraag2 mag {a} (het antwoord) bevatten."""
    i = maak(seed, False)[1]
    L.append(dict(dict(nr=f"014-{letter}", techniek=techniek, plaats=plaats, kop=kop, vraag=vraag, ballon=ballon,
                       maak=lambda o: maak(seed, o), vraag2=vraag2.format(a=i.get("antwoord"))), **k))


KOOPJES = dict(bron="Omroep Brabant, 27 december 2026", echt_plaats="Rosmalen (Brabant)",
               url="https://www.omroepbrabant.nl/nieuws/6041030/stormloop-op-kerstkoopjes-is-begonnen-het-is-een-groot-gekkenhuis")
z("A", "Zoek 'm", "Aapley", "Aap op de vlucht", "Waar zit de aap?", "Roekoe. Ik zoek ook vanuit de lucht.",
  lambda s, o: d.zoek(s, doel="1f412", lijkt=("1f43f", "1f98c", "1f99d"), opl=o, zicht=(.08, .18)), 13, "Daar! Links, achter de bomen.", ballon2="Roekoe. Zonder drone gevonden.", held="1f412", echt_plaats="Ripley County (Missouri, VS)",
  alt="Een winterbos vol bomen, met huisjes, sneeuwpoppen, een eekhoorn, een hert en een wasbeer. Linksboven hangt een briefje met de gezochte aap.",
  nieuws="Op eerste kerstdag ontsnapte een aapje en rende het bos in. Een man met een drone vond het op een boomstronk. Het is ongedeerd weer thuis.",
  bron="UPI via Yahoo, 29 december 2026", url="https://www.yahoo.com/news/articles/watch-drone-operator-finds-runaway-132935212.html")
z("B", "Tel mee", "Lichtdeurne", "Trekkers met lampjes", "Hoeveel trekkers rijden er mee?", "Roekoe. Een vrachtwagen telt niet.",
  optocht, 2, "Het zijn er {a}.", ballon2="Roekoe. Ik telde twee keer.", held="1f69c", echt_plaats="Deurne (Brabant)",
  alt="Een druk veld vol trekkers, vrachtwagens, bestelwagens en auto's, in allerlei maten en standen.",
  nieuws="Maandagavond reden 35 trekkers door Deurne, elk met honderden lampjes. Jonge boeren hadden de optocht bedacht. Jong en oud stond langs de weg.",
  bron="Omroep Brabant, 28 december 2026", url="https://www.omroepbrabant.nl/nieuws/6041220/jonge-boeren-brengen-licht-in-de-donkere-dagen-met-35-tractoren")
z("C", "Eén is anders", "Lampdrie", "Wie pikt die lampjes?", "Wie heeft geen lampje?", "Roekoe. Kleur telt niet.",
  lampjes, 5, "Deze heeft gewoon een nootje.", ballon2="Roekoe. De enige onschuldige.", held="1f43f", echt_plaats="Airdrie (Canada)",
  alt="Achtenveertig eekhoorns in zes rijen. Ze houden een gekleurd kerstlampje vast en kijken naar links of naar rechts.",
  nieuws="Vlak voor een lichtfestival verdwenen er kerstlampjes uit zo'n 15 bomen. De organisatie verdenkt eekhoorns: zo'n lampje lijkt op een nootje.",
  bron="AccuWeather/UPI, 13 december 2026", url="https://www.accuweather.com/en/weather-news/squirrels-blamed-for-stealing-christmas-lights-from-alberta-festival/1973591")
z("D", "Wie liegt?", "Foutcramento", "Letter kwijt op tas", "Eén is eerlijk. Wie maakte de typefout?", "Roekoe. Vier jokkebrokken.",
  lambda s, o: v.liegt(s, koppen=("1f43b", "1f427", "1f437", "1f98a", "1f42d"), opl=o, vlak="#D8CBE3"), 4, "{a} maakte de typefout.", ballon2="Roekoe. Ik schrijf nooit fouten.", held="1f43b", echt_plaats="Sacramento (Californië, VS)",
  alt="Vijf verdachten onder elkaar: een beer, een pinguïn, een varken, een vos en een muis. Elk zegt één zin.",
  nieuws="Een basketbalclub gaf 7.000 koeltassen weg met de naam van een tekenfilmheld erop. Er ontbrak één letter: de b. Fans krijgen een nieuwe tas.",
  bron="ClutchPoints, 29 december 2026", url="https://clutchpoints.com/nba/sacramento-kings/kings-news-sacramento-commits-bikini-bottom-size-blunder-with-spongebob-giveaway")
z("E", "Reken mee", "Koopmalen", "Kerst voor een prikkie", "Wat kost de laatste rij?", "Roekoe. Keer gaat voor plus.",
  lambda s, o: t.reken(s, items=("1f384", "1f514", "1f3e0"), opl=o), 4, "Dat is dan {a}.", ballon2="Roekoe. Een koopje.", held="1f384",
  alt="Vier sommen met plaatjes van kerstbomen, bellen en huisjes. Van drie sommen staat de uitkomst erbij, bij de laatste staat een vraagteken.",
  nieuws="Op 27 december ging in een tuincentrum de kerst weg met 40 procent korting. Voor kwart over acht stonden de eersten al te wachten. De deur ging om tien uur open.", **KOOPJES)
z("F", "Lucifers", "Schiebolledam", "Rekenfout aan de kraam", "Verleg 1 lucifer. Klopt de som?", "Roekoe. Eentje maar.",
  lambda s, o: v.lucifers(s, opl=o, vlak="#F0D9A8"), 12, "Zo klopt de som.", ballon2="Roekoe. Nu mijn wisselgeld.", held="oliebol", echt_plaats="Schiedam",
  alt="Een som gemaakt van lucifers, die niet klopt.",
  nieuws="Een oliebollenkraam kreeg voor de zesde keer op rij een 10 in een landelijke test. Een bol kost er 1,60 euro. Bij de nummer twee ben je 45 cent goedkoper uit.",
  bron="Welingelichte Kringen, 21 december 2026", url="https://www.welingelichtekringen.nl/samenleving/deze-oliebollenkraam-krijgt-voor-de-zesde-keer-een-10-maar-de-nummer-twee-van-nederland-kost-45-cent-minder-per-bol")
z("G", "Sudoku", "Kerstmalen", "Alles moet weg", "Wat hoort op het vraagteken?", "Roekoe. Elke rij, kolom en blok één keer.",
  uitverkoop, 6, "Antwoord {a}.", ballon2="Roekoe. Uitverkocht.", held="1f385",
  alt="Een sudoku van zes bij zes met plaatjes: een kerstboom, een bel, een huisje, een kerstman, een ster en een cadeau. In één vak staat een vraagteken.",
  nieuws="Een tuincentrum verkocht de laatste kerstspullen met 40 procent korting. Er gingen 40 tot 50 kerstbomen per uur de deur uit. Een medewerker noemde het een gekkenhuis.", **KOOPJES)
z("H", "Beeldcode", "Hippomond", "Baby zoekt een naam", "Welke naam bedacht de duif?", "Roekoe. Drie plaatjes, tien letters.",
  lambda s, o: t.beeldcode(s, woord="MODDER", beelden=(("1f319", "MAAN"), ("1f986", "EEND"), ("1f955", "WORTEL")), kop="Naam gezocht", sub="ik stem voor",
                           symbolen=("2b50", "1f514", "1f511", "1f36a", "1f412", "1f427", "1f418", "1f422", "1f344", "1f34e", "1f333", "1f3e0"), opl=o), 3, "M-O-D-D-E-R: Modder!", ballon2="Roekoe. Past precies.", held="1f99b", echt_plaats="Richmond (Virginia, VS)",
  alt="Een kaart met een naam van zes plaatjes. Eronder staan een maan, een eend en een wortel, elk met hun naam in dezelfde plaatjes.",
  nieuws="In een dierentuin is een dwergnijlpaardje geboren van zo'n 6 kilo. Het heeft nog geen naam. Iedereen mag er dit jaar nog een insturen.",
  bron="Local 12, 28 december 2026", url="https://local12.com/news/nation-world/zoo-seeking-public-input-on-name-of-rare-newborn-hippo")
z("I", "Patroon", "Putchester", "Hond in de put", "Wat hoort op het vraagteken?", "Roekoe. Let op dier, kleur en aantal.",
  lambda s, o: v.patroon(s, items=("1f415", "1f408", "1f407"), opl=o), 4, "Vak {a} klopt.", ballon2="Roekoe. Alles weer boven.", held="1f415", echt_plaats="Chester (New Jersey, VS)",
  alt="Negen gekleurde vakken met honden, katten en konijnen in verschillende aantallen. Het laatste vak is leeg. Rechts staan zes antwoorden.",
  nieuws="Een hond rende een heg in en viel twaalf meter diep in een oude put. De brandweer haalde hem er zonder schram uit. Diezelfde dag zat er ook een kat vast in een regenput.",
  bron="WRNJ Radio, 28 december 2026", url="https://wrnjradio.com/dog-rescued-from-40-foot-well-cat-retrieved-from-storm-drain-in-separate-incidents-in-chester/")
z("J", "Kubus", "Mobielfield", "Gevallen van 30 km", "Welke kubus vouw je hiervan?", "Roekoe. Dit is de doos. Vouw maar.",
  lambda s, o: t.kubus(s, opl=o, held="1f4f1"), 5, "Kubus {a} klopt.", ballon2="Roekoe. Goed inpakken, dat ding.", held="1f4f1", echt_plaats="Sheffield (Engeland)",
  alt="Links een bouwplaat van zes gekleurde vlakken met tekens en een telefoon. Rechts zes gevouwen kubussen.",
  nieuws="Boven Engeland viel een telefoon van bijna 30 kilometer hoogte, met opzet. Hij landde op gewone grond. Het is een officieel wereldrecord.",
  bron="Gizchina, 22 december 2026", url="https://www.gizchina.com/oppo/oppo-a7-ultra-fell-almost-30000-meters-for-a-guinness-record-but-oppos-own-fine-print-promises-nothing-about-everyday-drops")
if __name__ == "__main__":
    sys.exit(0 if bouw.bouw(HIER, L) else 1)
