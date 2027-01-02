"""Tien versies voor editie 018 (zo 3-1-2027), tien soorten die gisteren niet in de keuze zaten. Zondag, dus Echt of nep? mag mee.
Nieuw: sprookjes() = Sudoku met sprookjesplaatjes; bos() = Verschillen met eigen wegwijzers (wegwijzer.svg); heide() = Doolhof met een
wegwijzer in het midden; bever() = Kraak de code met twee gaten in de sleutel; kringloop() = Welk stukje past? met platenspeler.svg.
Gebruik: python3 kandidaten/018/maak.py  (alles)  of  maak.py c f  (alleen die versies)"""
import pathlib, sys
HIER = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HIER.parent.parent / ".claude/skills/dagkrant/scripts"))
import bouw, duif2 as d, duif3 as t, duif4 as v
L = []


def sprookjes(seed, opl=False):
    h, i = t.sudoku(seed, items=["1f409", "1f3f0", "1f438", "1f344", "1f451", "1f43a"], opl=opl, max_vast=10, min_kand=4)
    return h.replace('fill="#D9C9A6"', 'fill="#C9D9B8"'), i


def heide(seed, opl=False):
    h, i = t.doolhof(seed, buit="wegwijzer", opl=opl)
    return h.replace('fill="#9CC27A"', 'fill="#B9A3C9"'), i


# Het bos: achterste eerst
BOS = [("wolk", "2601", 250, 72, 78, False), ("zon", "2600", 905, 84, 66, False), ("vogel", "1f426", 470, 92, 54, False),
       ("den1", "1f332", 60, 196, 122, False), ("boom1", "1f333", 168, 190, 108, False), ("den2", "1f332", 372, 190, 112, False), ("boom2", "1f333", 640, 190, 112, False),
       ("den3", "1f332", 745, 196, 122, False), ("den4", "1f332", 925, 200, 116, False),
       ("wijzer1", "wegwijzer", 268, 222, 104, False), ("wijzer2", "wegwijzer", 842, 232, 104, True), ("wijzer3", "wegwijzer", 480, 330, 136, False),
       ("hert", "1f98c", 130, 322, 112, False), ("eekhoorn", "1f43f", 335, 330, 74, False), ("paddo", "1f344", 232, 344, 54, False), ("egel", "1f994", 620, 344, 66, False),
       ("fiets", "1f6b2", 760, 330, 104, False), ("uil", "1f989", 908, 334, 70, False)]
BOS_BG = f'''<svg class="bg" viewBox="0 0 {d.SW} 362"><rect width="{d.SW}" height="362" fill="#CFE1E6"/>
<path d="M0 160 C200 138 420 170 640 148 C800 136 900 156 {d.SW} 144 V362 H0Z" fill="#A9BF86" stroke="{d.INK}" stroke-width="4"/>
<path d="M0 262 C220 236 420 262 620 246 C780 236 900 256 {d.SW} 248 V362 H0Z" fill="#DCC79B" stroke="{d.INK}" stroke-width="4"/></svg>'''
BOS_ANDERS = {"wijzer1": "weg", "wijzer3": "spiegel", "boom2": "wissel", "eekhoorn": "spiegel", "paddo": "weg", "fiets": "spiegel", "vogel": "weg"}


def bos(seed, opl=False):
    return t.verschillen(seed, BOS, BOS_BG, {"boom2": "1f332"}, spiegel=("wijzer3", "eekhoorn", "fiets"), vast=BOS_ANDERS, aantal=7, opl=opl, labels=("gisteren", "vandaag"))


def bever(seed, opl=False, woord="BEVER", weg="BV"):
    """Twee letters zijn uit de sleutel gevallen. W, L, N en Z staan er wel in, dus wever, lever, never en zever vallen af."""
    oud = d.SYMBOLEN; d.SYMBOLEN = ["1f692", "26f5", "1f6de", "1f30a", "1f420", "2744", "1f986", "2693"]
    try: h, i = d.code(seed, woord=woord, afleiders="WLNZ", opl=opl)
    finally: d.SYMBOLEN = oud
    h = h.replace("Fijne dagen!", "Dier uit de kou").replace("groetjes van", "ik gok dat het dit was:").replace("/1f54a.svg", "/1f692.svg", 1)
    h = h.replace('<p class="groet">', '<p class="groet" style="font-size:62px;margin-right:110px">')
    if not opl:
        for c in weg: h = h.replace(f"<i>=</i><b>{c}</b>", f'<i>=</i><b style="color:{d.ROOD}">?</b>')
    return h, dict(i, weggelaten=weg)


def kringloop(seed, opl=False):
    return t.stukje(seed, decor=["1f3b8", "1f4da", "1f9f8", "1f6cb", "1f5bc", "1f4f7", "1f3ba", "1f455", "1f4fd", "1f570", "1f3a9", "1f4fb"], held="platenspeler", opl=opl, achter="#EAD9C0")


def z(letter, techniek, plaats, kop, vraag, ballon, maak, seed, vraag2, **k):
    """vraag2 mag {a} (het antwoord) bevatten."""
    i = maak(seed, False)[1]
    L.append(dict(dict(nr=f"018-{letter}", techniek=techniek, plaats=plaats, kop=kop, vraag=vraag, ballon=ballon,
                       maak=lambda o: maak(seed, o), vraag2=vraag2.format(a=i.get("antwoord"))), **k))


EFT = dict(bron="Omroep Brabant, 1 januari 2027", url="https://www.omroepbrabant.nl/nieuws/6040179/efteling-bestaat-75-jaar-python-was-een-moedige-stap-vooruit")
WEG = dict(bron="XON, 31 december 2026", held="wegwijzer", url="https://xon.nu/nieuws/verdwenen-wegwijzers-uit-lunteren-opgedoken-in-fries-dorp-donkerbroek/")
TAXI = dict(held="1f369", url="https://www.forbes.com/sites/peterlyon/2026/12/29/the-funniest-car-stories-of-2026-a-flying-tesla-and-420-lost-donuts/")
z("A", "Sudoku", "Draaksheuvel", "Sprookjesbos wordt 75", "Wat hoort op het vraagteken?", "Roekoe. Elke rij, kolom en blok één keer.",
  sprookjes, 10, "Antwoord {a}.", ballon2="Roekoe. En ze leefden nog lang.", held="1f409", echt_plaats="Kaatsheuvel (Brabant)",
  alt="Een sudoku van zes bij zes met sprookjesplaatjes: een draak, een kasteel, een kikker, een paddenstoel, een kroon en een wolf. In één vak staat een vraagteken.",
  nieuws="De Efteling bestaat dit jaar 75 jaar. Het begon in de jaren dertig met een speelveld. In 1952 ging het Sprookjesbos open.", **EFT)
z("B", "Woordzoeker", "Woordsheuvel", "Sprookje kwijt", "Welk woord staat er niet in?", "Roekoe. Zeven wel, één niet.",
  lambda s, o: v.woordzoeker(s, woorden=("DRAAK", "HEKS", "KASTEEL", "KABOUTER", "PRINSES", "TROL", "WOLF", "PYTHON"), opl=o), 2, "{a} ontbreekt.", held="1f3f0", echt_plaats="Kaatsheuvel (Brabant)",
  alt="Een letterveld van tien bij tien. Rechts staan acht woorden met de letters A tot en met H: draak, heks, kasteel, kabouter, prinses, trol, wolf en python.",
  nieuws="De Efteling wordt 75. In 1981 kwam er een achtbaan, de Python. Het was toen de grootste, snelste en langste van Europa. Daarna kwamen er veel meer bezoekers.", **EFT)
z("C", "Doolhof", "Dwaalteren", "Alle wegwijzers weg", "Welke weg leidt naar het midden?", "Roekoe. Ik vlieg er gewoon overheen.",
  heide, 39, "Via {a} kom je er.", ballon2="Roekoe. Bordje gemist? Ik ook.", echt_plaats="Lunteren (Gelderland)",
  alt="Een doolhof met vier ingangen, A tot en met D. In het midden staat een wegwijzer.",
  nieuws="Twaalf wegwijzers naar het middelpunt van Nederland verdwenen in één nacht. Op een bordje stond: het middelpunt verhuist tijdelijk naar het noorden.", **WEG)
z("D", "Verschillen", "Donkerzoek", "3000 kilo foetsie", "Zoek de 7 verschillen.", "Roekoe. Kijk ook welke kant ze op wijzen.",
  bos, 1, "Deze 7 dingen zijn anders.", ballon2="Roekoe. En ik heb niks gehoord.", echt_plaats="Donkerbroek (Friesland)",
  alt="Twee keer bijna dezelfde tekening van een bos onder elkaar, met bomen, gele wegwijzers, een hert, een eekhoorn, een egel, een uil en een fiets.",
  nieuws="Een oudejaarsploeg haalde twaalf wegwijzers uit Lunteren hierheen. Elk bord weegt zo'n 250 kilo. Na de stunt gaan ze allemaal weer terug.", **WEG)
z("E", "Wie woont waar?", "Donut York", "420 donuts vergeten", "In welk huis liggen de donuts?", "Roekoe. Vraag maar niet waarom.",
  lambda s, o: t.wiewoont(s, dieren=("1f98a", "1f43b", "1f431", "1f989"), dingen=("1f369", "1fa84", "1f420", "1f333"), opl=o), 4, "In huis {a}.", ballon2="Roekoe. Er mist er nu één.", echt_plaats="New York (VS)",
  alt="Vier huizen op een rij met een rode, blauwe, groene en gele deur. Eronder staan aanwijzingen met een vos, beer, kat, uil, donut, toverstaf, vis en boom.",
  nieuws="Wat vergeten mensen in een taxi? In 2026 bijvoorbeeld 420 donuts, levende vissen, een toverstaf en twee bomen. In New York gebeurt het van alle Amerikaanse steden het vaakst.",
  bron="Forbes, 29 december 2026, en Uber, 2 juni 2026", **TAXI)
z("F", "Reken mee", "Amerikwijt", "Gebit in de taxi", "Wat kost de laatste rij?", "Roekoe. Keer gaat voor plus.",
  lambda s, o: t.reken(s, items=("1f9b7", "1f369", "1fa84"), opl=o), 1, "Dat is dan {a}.", ballon2="Roekoe. Poets ze wel even.", echt_plaats="de Verenigde Staten",
  alt="Vier sommen met plaatjes van tanden, donuts en toverstafjes. Van drie sommen staat de uitkomst erbij, bij de laatste staat een vraagteken.",
  nieuws="In taxi's bleef van alles liggen: een kunstgebit met twee tanden, twee trouwjurken en zelfs een afwasmachine. Telefoons worden nog steeds het vaakst vergeten.",
  bron="Forbes, 29 december 2026", **dict(TAXI, held="1f9b7"))
z("G", "Kraak de code", "Raadselkanaal", "Wat zwom daar?", "Welk dier was het, denkt de duif?", "Roekoe. Twee letters zijn weg.",
  bever, 1, "B-E-V-E-R: een bever!", ballon2="Roekoe. Ik gok maar wat.", held="1f692", echt_plaats="Musselkanaal (Groningen)",
  alt="Een kaart met een woord van vijf plaatjes. Eronder staat een sleutel van acht plaatjes met letters, maar bij twee plaatjes staat een vraagteken.",
  nieuws="De brandweer haalde op nieuwjaarsdag met een boot een dier uit ijskoud water. Het is weer vrijgelaten. Welk dier het was? Dat is niet duidelijk.",
  bron="NoorderNieuws, 1 januari 2027", url="https://noordernieuws.nl/2027/01/brandweer-redt-dier-uit-ijskoud-water/")
z("H", "Lucifers", "Muntschijndel", "25 jaar euro's", "Verleg 1 lucifer. Klopt de som?", "Roekoe. Eentje maar.",
  lambda s, o: v.lucifers(s, opl=o, vlak="#C9DCE8"), 5, "Zo klopt de som.", ballon2="Roekoe. In guldens was het lastiger.", held="1fa99", echt_plaats="Schijndel (Brabant)",
  alt="Een som gemaakt van lucifers, die niet klopt.",
  nieuws="25 jaar geleden kregen we de euro. Een muntenkenner betaalde toen in Berlijn een curryworst met een munt met Beatrix erop. De verkoper twijfelde even.",
  bron="Omroep Brabant, 1 januari 2027", url="https://www.omroepbrabant.nl/nieuws/6041731/geertje-herinnert-zich-eerste-eurobiljet-nog-goed-ik-vond-ze-heel-lelijk")
z("I", "Welk stukje past?", "Galmkerk", "Muziekbox uit 1929", "Welk stukje past in het gat?", "Roekoe. Let op de randen.",
  kringloop, 1, "Stukje {a} past.", ballon2="Roekoe. Zet hem maar aan.", held="platenspeler", echt_plaats="Almkerk (Brabant)",
  alt="Een volle kringloopwinkel met gitaren, boeken, knuffels, banken, klokken en camera's. In het midden zit een gat. Eronder staan vier stukjes, A tot en met D.",
  nieuws="Een kringloopwinkel zocht kerstspullen en vond een platenspeler in een koffer, uit ongeveer 1929. Hij lag al een jaar vergeten in de berging. Prijs: 75 euro.",
  bron="Omroep Brabant, 1 januari 2027", url="https://www.omroepbrabant.nl/nieuws/6041722/de-voorloper-van-de-draagbare-muziekbox-werd-deze-week-in-almkerk-gevonden")
z("J", "Echt of nep?", "Muggifton", "Echt of verzonnen?", "Welke kop heb ik verzonnen?", "Roekoe. Twee zijn echt waar.",
  lambda s, o: d.koppen3(s, [("1f99f", "Stad laat om middernacht reuzenmug zakken"), ("1f692", "Brandweer redt dier, niemand weet welk")],
                         ("1f994", "Egel slaapt in tuba, concert afgelast"), opl=o), 3, "{a} heb ik verzonnen.", ballon2="Roekoe. De tuba is leeg.", held="1f99f", echt_plaats="Tifton (Georgia, VS)",
  alt="Drie krantenknipsels met de letters A, B en C: een over een mug, een over de brandweer en een over een egel.",
  nieuws="Met oud en nieuw laten ze hier een reuzenmug zakken in plaats van een bal. En in Musselkanaal redde de brandweer een dier, maar welk?",
  bron="WSB-TV, 30 december 2026, en NoorderNieuws, 1 januari 2027", url="https://www.yahoo.com/lifestyle/pets-animals/articles/georgia-towns-ring-2027-dropping-192917855.html")
if __name__ == "__main__":
    sys.exit(0 if bouw.bouw(HIER, L) else 1)
