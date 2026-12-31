"""Tien versies voor editie 016 (vr 1-1-2027), tien soorten die gisteren niet in de keuze zaten.
Nieuw: kaarten() = 35 dezelfde speelkaarten, op precies één kaart valt een steen minder; winkel() = Ooggetuige bij een supermarkt;
haven() = Verschillen met een woonboot naast een landingsbaan; wekker() = Kraak de code met twee gaten in de sleutel.
Gebruik: python3 kandidaten/016/maak.py  (alles)  of  maak.py c f  (alleen die versies)"""
import pathlib, random, sys
HIER = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HIER.parent.parent / ".claude/skills/dagkrant/scripts"))
import bouw, duif2 as d, duif3 as t, duif4 as v
L = []


def kaarten(seed, opl=False, kol=7, rij=5):
    """Eén is anders: 35 speelkaarten in wisselende kleuren (telt niet), elk met een wolk en vier vallende stenen. Op één kaart zijn het er drie."""
    r = random.Random(seed); doel = (r.randrange(1, rij - 1), r.randrange(1, kol - 1))
    cw, ch, uit, tel = d.SW / kol, d.SH / rij, [], []
    kleuren = ["#C9DCE8", "#F0D9A8", "#D5E5C8", "#E9CFCB", "#DAD0E6"]
    vier = [(25, 57), (50, 68), (75, 56), (49, 98)]
    for y in range(rij):
        for x in range(kol):
            raak = (y, x) == doel; cx, cy = cw * (x + .5), ch * (y + .5)
            st = [(a + r.uniform(-3, 3), b + r.uniform(-3, 3)) for a, b in vier]
            if raak: st.pop(r.randrange(4)); plek = (cx, cy)
            tel.append(len(st))
            stenen = "".join(f'<path d="M-10 4 L-6 -8 L5 -10 L11 -1 L7 8 L-4 9 Z" fill="#8A8F98" transform="translate({a:.1f} {b:.1f}) rotate({r.uniform(0, 360):.0f})"/>' for a, b in st)
            uit.append(f'<g transform="translate({cx:.0f} {cy:.0f}) rotate({r.uniform(-7, 7):.1f}) scale(1.12) translate(-50 -61)" stroke="{d.INK}" stroke-width="3.6" stroke-linejoin="round"{" opacity=" + chr(34) + ".3" + chr(34) if opl and not raak else ""}>'
                       f'<rect width="100" height="122" rx="9" fill="{d.WIT}"/><rect x="8" y="8" width="84" height="106" rx="4" fill="{r.choice(kleuren)}"/>'
                       f'<path d="M26 40 C14 40 14 25 27 25 C30 13 48 11 53 21 C66 14 80 23 74 33 C76 38 72 40 68 40 Z" fill="#fff"/>{stenen}</g>')
    return (f'<svg class="bg" viewBox="0 0 {d.SW} {d.SH}"><rect width="{d.SW}" height="{d.SH}" fill="#2F5D50"/>{"".join(uit)}</svg>' + (d.cirkel(*plek, 80, 78) if opl else ""),
            dict(antwoord=f"rij {doel[0] + 1}, kaart {doel[1] + 1}", aantal=kol * rij, uniek=tel.count(3) == 1 and tel.count(4) == kol * rij - 1))


_getuige = d.getuige
def winkel(seed, fase="kijk"):
    """Ooggetuige, maar overdag voor een supermarkt: een vogel gaat er met een garnaal vandoor."""
    oud = d.sneeuw; d.sneeuw = lambda *a: ""
    try: h, i = _getuige(seed, fase, buit="1f990", dief="1f426")
    finally: d.sneeuw = oud
    h = h.replace('fill="#2B3F5C"', 'fill="#8FC1D6"').replace(f'V{d.SH} H0Z" fill="{d.WIT}"', f'V{d.SH} H0Z" fill="#B9BEC4"').replace("/1f3e0.svg", "/1f3ea.svg").replace("/1f332.svg", "/1f333.svg")
    return h, i
d.getuige = winkel

# De haven: achterste eerst. Een startbaan met vliegtuigen, water, boten.
HAVEN = [("wolk1", "2601", 150, 74, 84, False), ("wolk2", "2601", 520, 66, 64, False), ("zon", "2600", 902, 84, 66, False), ("vlieger", "2708", 336, 104, 74, False),
         ("huis1", "1f3e0", 70, 186, 88, False), ("boom1", "1f333", 160, 186, 82, False), ("huis2", "1f3e1", 258, 186, 92, False), ("den", "1f332", 372, 186, 86, False), ("boom2", "1f333", 730, 186, 82, False),
         ("vliegtuig", "2708", 600, 226, 112, False), ("auto", "1f697", 850, 194, 72, False),
         ("woonboot", "1f3e1", 440, 318, 118, False), ("boot1", "26f5", 170, 330, 104, False), ("boot2", "26f5", 800, 330, 112, True), ("eend", "1f986", 300, 344, 60, False),
         ("gans", "1f9a2", 632, 350, 66, False), ("boei", "1f6de", 908, 350, 56, False), ("zeehond", "1f9ad", 60, 354, 74, False)]
HAVEN_BG = f'''<svg class="bg" viewBox="0 0 {d.SW} 362"><rect width="{d.SW}" height="362" fill="#C5DCE3"/>
<path d="M0 150 H{d.SW} V362 H0Z" fill="#A9BF86" stroke="{d.INK}" stroke-width="4"/><path d="M0 182 H{d.SW} V232 H0Z" fill="#7D828A" stroke="{d.INK}" stroke-width="4"/>
<path d="M10 212 H{d.SW}" stroke="{d.WIT}" stroke-width="6" stroke-dasharray="44 32"/><path d="M0 244 Q60 232 120 244 T240 244 T360 244 T480 244 T600 244 T720 244 T840 244 T960 244 T1080 244 V362 H0Z" fill="#5FA0B8" stroke="{d.INK}" stroke-width="4"/>
<path d="M358 306 H522 L504 340 H376 Z" fill="#8A5A3C" stroke="{d.INK}" stroke-width="5" stroke-linejoin="round"/></svg>'''
HAVEN_ANDERS = {"boom1": "wissel", "vlieger": "spiegel", "boot1": "spiegel", "eend": "spiegel", "wolk2": "weg", "auto": "wissel", "boei": "weg"}


def haven(seed, opl=False):
    return t.verschillen(seed, HAVEN, HAVEN_BG, {"boom1": "1f332", "auto": "1f699"}, spiegel=("vlieger", "boot1", "eend"), vast=HAVEN_ANDERS, aantal=7, opl=opl, labels=("foto 1", "foto 2"))


def wekker(seed, opl=False, woord="WEKKER", weg="WR"):
    """Kraak de code, maar twee letters zijn uit de sleutel gevallen. L, B, D en N staan er wel in, dus lekker, bekken en dekken vallen af."""
    oud = d.SYMBOLEN; d.SYMBOLEN = ["2b50", "1f319", "1f680", "1fa90", "1f52d", "1f6f0", "1f989", "2601"]
    try: h, i = d.code(seed, woord=woord, afleiders="LBDN", opl=opl)
    finally: d.SYMBOLEN = oud
    h = h.replace("Fijne dagen!", "Kijk maandag omhoog").replace("groetjes van", "vergeet niet je").replace("/1f54a.svg", "/1f320.svg")
    h = h.replace('<p class="groet">', '<p class="groet" style="font-size:62px;margin-right:110px">')
    if not opl:
        for c in weg: h = h.replace(f"<i>=</i><b>{c}</b>", f'<i>=</i><b style="color:{d.ROOD}">?</b>')
    return h, dict(i, weggelaten=weg)


def pannen(seed, opl=False):
    h, i = t.sudoku(seed, items=["1f373", "1f944", "1f941", "1f3ba", "1f514", "1fa87"], opl=opl, max_vast=10, min_kand=4)
    return h.replace('fill="#D9C9A6"', 'fill="#BFD3C6"'), i


def z(letter, techniek, plaats, kop, vraag, ballon, maak, seed, vraag2, **k):
    """vraag2 mag {a} (het antwoord) bevatten."""
    i = maak(seed, False)[1]
    L.append(dict(dict(nr=f"016-{letter}", techniek=techniek, plaats=plaats, kop=kop, vraag=vraag, ballon=ballon,
                       maak=lambda o: maak(seed, o), vraag2=vraag2.format(a=i.get("antwoord"))), **k))


KAART = dict(bron="UPI via Yahoo, 31 december 2026", echt_plaats="Ashwaubenon (Wisconsin, VS)", held="1f3c6", url="https://www.yahoo.com/lifestyle/pets-animals/articles/watch-magic-gathering-player-collects-160105789.html")
BOOT = dict(bron="Secret Boston, 29 december 2026", echt_plaats="Winthrop (Massachusetts, VS)", held="2693", url="https://secretboston.co/logan-airport-houseboat/")
SLANG = dict(bron="UPI via Yahoo, 31 december 2026", echt_plaats="Sunshine Coast (Australië)", held="1f40d", url="https://www.yahoo.com/lifestyle/pets-animals/articles/watch-family-finds-large-python-171107865.html")
z("A", "Eén is anders", "Kaartwaubenon", "159.156 keer dezelfde", "Welke kaart is anders?", "Roekoe. Kleur telt niet.",
  kaarten, 4, "Hier valt een steen minder.", ballon2="Roekoe. Nu die andere 159.121 nog.",
  alt="Vijfendertig speelkaarten in vijf rijen. Op elke kaart staat een wolk waar stenen uit vallen. De achtergrond van de kaarten heeft verschillende kleuren.",
  nieuws="Een man spaart al jaren één en dezelfde speelkaart, met stenen die uit de lucht vallen. Hij heeft er nu 159.156. Dat is een officieel wereldrecord.", **KAART)
L.append(dict(nr="016-B", techniek="Ooggetuige", plaats="Garnalisco", kop="Garnaal gepikt", soort="getuige", seed=2, held="1f990", echt_plaats="Frisco (Texas, VS)",
  alt="Een blauwe vogel gaat er voor een supermarkt vandoor met een reusachtige garnaal aan een touwtje. Er staat ook een boom.",
  nieuws="Een vogel hipte rond in de visvitrine van een supermarkt en vloog weg met een garnaal in zijn snavel. De winkel gooide de vis weg en maakte alles schoon.",
  bron="UPI via Yahoo, 31 december 2026", url="https://www.yahoo.com/news/articles/watch-bird-gets-seafood-case-143137741.html"))
z("C", "Verschillen", "Drijfthrop", "Woonboot op de vlucht", "Zoek de 7 verschillen.", "Roekoe. Kijk ook in de lucht.",
  haven, 1, "Deze 7 dingen zijn anders.", ballon2="Roekoe. Ik land liever op een dak.",
  alt="Twee keer bijna dezelfde tekening onder elkaar: een landingsbaan met een vliegtuig, huizen en bomen, en daarvoor water met een woonboot, motorboten en vogels.",
  nieuws="Een woonboot met twee verdiepingen sloeg los in een storm. Hij dreef ruim een kilometer weg en strandde naast de landingsbaan van Boston. Er was niemand aan boord.", **BOOT)
z("D", "Beeldcode", "Ankerthrop", "Boot zoekt haven", "Wat is er nodig aan boord?", "Roekoe. Raad eerst de plaatjes.",
  lambda s, o: t.beeldcode(s, woord="ANKER", beelden=(("1f9c0", "KAAS"), ("1f43b", "BEER"), ("1f34c", "BANAAN")), kop="Woonboot kwijt!", sub="voortaan gebruik ik een",
                           symbolen=("2b50", "1f514", "1f511", "1f36a", "1f427", "1f422", "1f344", "1f333"), opl=o), 3, "A-N-K-E-R: een anker!", ballon2="Roekoe. Of een lang touw.",
  alt="Een briefje met een woord van vijf plaatjes. Eronder staan een stuk kaas, een beer en een banaan, elk met hun naam in dezelfde plaatjes.",
  nieuws="Na een storm lag er een woonboot op de rotsen naast een vliegveld. De vliegtuigen stegen er gewoon langs op. Een stuk steiger was meegedreven.", **BOOT)
z("E", "Verstopveld", "Slangshine", "Slang in de wc", "Onder welke letter ligt een slang?", "Roekoe. Ik ga wel buiten.",
  lambda s, o: v.verstop(s, buit="1f40d", opl=o), 5, "Onder {a} ligt er zeker een.", ballon2="Roekoe. Langzaam achteruit lopen.",
  alt="Een veld van zes bij zes vakken. Cijfers vertellen hoeveel buurvakken een slang verstoppen. Vijf vakken hebben een letter.",
  nieuws="Midden in de nacht vond een gezin een grote python in de badkamer. Hij lag opgerold achter het wc-papier. Een slangenvanger zette hem weer buiten.", **SLANG)
z("F", "Kubus", "Rolshine", "Lekker zacht liggen", "Welke doos vouw je hiervan?", "Roekoe. Vouw in je hoofd.",
  lambda s, o: t.kubus(s, opl=o, held="1f9fb"), 7, "Doos {a} klopt.", ballon2="Roekoe. Eerst kijken wat erachter ligt.",
  alt="Links een bouwplaat van zes gekleurde vlakken met tekens en een rol wc-papier. Rechts zes gevouwen dozen.",
  nieuws="Een python koos het zachtste plekje van het huis: naast de pakken wc-papier. De slangenvanger kwam om half drie 's nachts langs. Het dier is weer buiten.", **SLANG)
z("G", "Sudoku", "Rammelgrave", "Potten, pannen, herrie", "Wat hoort op het vraagteken?", "Roekoe. Elke rij, kolom en blok één keer.",
  pannen, 6, "Antwoord {a}.", ballon2="Roekoe. En nu graag stilte.", held="1f373", echt_plaats="Grave (Brabant)",
  alt="Een sudoku van zes bij zes met plaatjes: een pan met ei, een lepel, een trommel, een trompet, een bel en sambaballen. In één vak staat een vraagteken.",
  nieuws="Dit stadje luidde het oude jaar uit met potten en pannen. De herrie kwam zo uit het keukenkastje. De optocht vertrok vanaf de Markt.",
  bron="Omroep Brabant, 31 december 2026", url="https://www.omroepbrabant.nl/nieuws/6041742/zo-klinkt-oudjaarsdag-in-brabant-van-carbid-tot-potten-en-pannen")
z("H", "Kraak de code", "Sterrenbrabant", "Honderd per uur", "Wat mag je niet vergeten?", "Roekoe. Twee letters zijn weg. Denk zelf.",
  wekker, 5, "W-E-K-K-E-R: je wekker!", ballon2="Roekoe. Ik wens een kruimel.", held="1f320", echt_plaats="Brabant (en de rest van Nederland)",
  alt="Een kaart met een woord van zes plaatjes. Eronder staat een sleutel van acht plaatjes met letters, maar bij twee plaatjes staat een vraagteken.",
  nieuws="In de nacht van 3 op 4 januari vallen er tot 100 sterren per uur. Kijk tussen 5 en 7 uur 's ochtends, op een donkere plek. Het moet dan wel helder zijn.",
  bron="Omroep Brabant, 31 december 2026", url="https://www.omroepbrabant.nl/nieuws/6041269/tot-wel-100-vallende-sterren-per-uur-op-dit-moment-moet-je-kijken")
z("I", "Reken mee", "Oliebolburg", "Al wakker om drie uur", "Wat kost de laatste rij?", "Roekoe. Keer gaat voor plus.",
  lambda s, o: t.reken(s, items=("oliebol", "1f34e", "1f369"), opl=o), 6, "Dat is dan {a}.", ballon2="Roekoe. De kruimels zijn voor mij.", held="oliebol", echt_plaats="Tilburg (Brabant)",
  alt="Vier sommen met plaatjes van oliebollen, appels en donuts. Van drie sommen staat de uitkomst erbij, bij de laatste staat een vraagteken.",
  nieuws="Op oudjaarsdag stond een bakker om drie uur 's nachts al te bakken. Eén bestelling was voor 600 oliebollen. Zelf eet hij er elke dag nog eentje.",
  bron="Omroep Brabant, 31 december 2026", url="https://www.omroepbrabant.nl/nieuws/6041586/terwijl-tilburg-nog-slaapt-bakt-hemmo-oliebollen-eet-ze-zelf-elke-dag")
z("J", "Lucifers", "Telwaubenon", "Even natellen", "Verleg 1 lucifer. Klopt de som?", "Roekoe. Eentje maar.",
  lambda s, o: v.lucifers(s, opl=o, vlak="#CFDCE6"), 9, "Zo klopt de som.", ballon2="Roekoe. Tellen is een vak.",
  alt="Een som gemaakt van lucifers, die niet klopt.",
  nieuws="In een spellenwinkel telden spelers samen 159.156 dezelfde kaarten na. Het klopte: een wereldrecord. De verzamelaar heeft er alweer 465 bij.", **KAART)
if __name__ == "__main__":
    sys.exit(0 if bouw.bouw(HIER, L) else 1)
