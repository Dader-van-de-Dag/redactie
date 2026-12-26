"""Tien versies voor editie 011 (zo 27-12-2026), tien soorten uit duif4.py, geen enkele van gisteren.
Gebruik: python3 kandidaten/011/maak.py  (alles)  of  maak.py c f  (alleen die versies)"""
import pathlib, sys
HIER = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HIER.parent.parent / ".claude/skills/dagkrant/scripts"))
import bouw, duif4 as v
L = []
BEAMER = dict(held="1f4fd", echt_plaats="Eindhoven (Brabant)", bron="Omroep Brabant, 25 december 2026",
              url="https://www.omroepbrabant.nl/nieuws/6040886/deze-honderd-jaar-oude-beamer-toverde-ansichtkaarten-op-de-muur")
HUPS = dict(held="1f998", echt_plaats="Spring (Texas, VS)", bron="Fox News, 14 december 2026",
            url="https://www.foxnews.com/us/runaway-kangaroo-leads-texas-deputies-late-night-chase-hopping-suburban-neighborhood")
CHOCO = dict(held="1f682", echt_plaats="Milaan (Italië)", bron="Guinness World Records, terugblik december 2026",
             url="https://www.guinnessworldrecords.com/news/2026/12/best-world-records-of-2026-from-huge-chocolate-sculpture-to-woman-with-the-longest-hair")


def z(letter, techniek, plaats, kop, vraag, ballon, maak, seed, vraag2, **k):
    """vraag2 mag {a} (het antwoord) en {k} (aantal kaatsen) bevatten."""
    i = maak(seed, False)[1]
    L.append(dict(dict(nr=f"011-{letter}", techniek=techniek, plaats=plaats, kop=kop, vraag=vraag, ballon=ballon,
                       maak=lambda o: maak(seed, o), vraag2=vraag2.format(a=i["antwoord"], k=i.get("kaatsen"))), **k))


z("A", "Kaats de straal", "Straalhoven", "Oma's beamer", "Waar komt het licht eruit?", "Roekoe. Volg de spiegels.",
  lambda s, o: v.straal(s, bron="1f4fd", opl=o, min_kaats=11), 27, "Bij {a}, na {k} spiegels.", ballon2="Roekoe. Ik zag sterretjes.",
  nieuws="In een kringloopwinkel staat een beamer van ruim honderd jaar oud. Twee lampen en een spiegel gooien een ansichtkaart op de muur. Zo keek je vroeger thuis plaatjes.", **BEAMER)
z("B", "Verstopveld", "Muntliempde", "Schat in de wei", "Onder welke letter ligt een munt?", "Roekoe. Eerst denken, dan graven.",
  lambda s, o: v.verstop(s, buit="1fa99", opl=o), 1, "Onder {a} ligt er zeker een.", ballon2="Roekoe. Mijn poten zijn vies.",
  held="1fa99", echt_plaats="Liempde (Brabant)", nieuws="In een weiland zijn tientallen eeuwenoude munten gevonden, allemaal bij elkaar. Een archeoloog noemt het een echte schat. De munten zijn met grond en al meegenomen voor onderzoek.",
  bron="Brabants Centrum, 24 december 2026", url="https://www.brabantscentrum.nl/liempde/liempde/64693/leemskuilen-geeft-rijke-muntschat-bloot")
z("C", "Spring mee", "Springeroe", "Huppel naar huis", "Welke start komt bij het huis?", "Roekoe. Ik vlieg liever.",
  lambda s, o: v.spring(s, buit="1f3e0", opl=o), 5, "Start {a} komt thuis.",
  nieuws="Een kangoeroe ontsnapte terwijl zijn baas kerstlampjes ophing. Hij hupte 's avonds door de straten, met agenten erachteraan. Hij kwam ongedeerd weer thuis.", **HUPS)
z("D", "Rebus", "Hopspring", "Los in de straat", "Wie liep hier los?", "Roekoe. Zeg het hardop.",
  lambda s, o: v.rebus([("1f408", "KAT", "T=N"), ("1f42e", "KOE", "K=G"), ("1f456", "BROEK", "-B -K")], "KANGOEROE", opl=o, vlak="#2B3F5C"), 0, "Een kangoeroe!", ballon2="Roekoe. Zonder broek, trouwens.",
  nieuws="Agenten zaten 's avonds achter een loslopende kangoeroe aan, dwars door een woonwijk. Zijn baas hing net kerstlampjes op. De kangoeroe kwam ongedeerd thuis.", **HUPS)
z("E", "Weegschaal", "Chocolaan", "Trein om op te eten", "Hoeveel repen houden dit recht?", "Roekoe. Niet snoepen.",
  lambda s, o: v.weeg(s, items=("1f682", "1f370", "1f369", "1f36b"), opl=o), 9, "{a} repen.",
  nieuws="In Milaan stond dit jaar een trein van chocola: ruim 55 meter lang, met 22 wagons. Elke wagon weegt tot 160 kilo. Het is het langste beeld van chocola ooit.", **CHOCO)
z("F", "Gedraaid", "Milacao", "Eén stuk past niet", "Welk stuk chocola is een spiegelbeeld?", "Roekoe. Draai in je hoofd.",
  lambda s, o: v.gedraaid(s, opl=o, kleur="#7A4A2B", vlak="#F3D9DF"), 6, "Stuk {a} is gespiegeld.",
  nieuws="Voor de langste chocoladetrein ooit sneden makers zo'n 5000 stukken met de hand. De trein werd ruim 55 meter lang en kreeg 22 wagons. Het bouwen duurde vier maanden.", **dict(CHOCO, bron="Guinness World Records, februari en december 2026"))
z("G", "Woordzoeker", "Snuffelmalen", "Koopje kwijt", "Welk woord staat er niet in?", "Roekoe. Ik zocht kruimels.",
  lambda s, o: v.woordzoeker(s, woorden=("KOALA", "TREINTJE", "KNUFFEL", "KRAAM", "STENEN", "FILM", "KAARTEN", "HOND"), opl=o), 7, "Woord {a} is kwijt.",
  held="1f428", echt_plaats="Rosmalen (Brabant)", nieuws="Op tweede kerstdag was het druk op een snuffelmarkt. Iemand kocht een treintje en een koala van vijf euro. Een hond mocht mee in een kinderwagen, zodat niemand op hem trapte.",
  bron="Omroep Brabant, 26 december 2026", url="https://www.omroepbrabant.nl/nieuws/6040996/geen-woonboulevard-maar-de-snuffelmarkt-op-tweede-kerstdag")
z("H", "Tel mee", "Kwakbush", "Kwak, af!", "Hoeveel eenden tel je?", "Roekoe. Zwanen tellen niet.",
  lambda s, o: v.tel(s, doel="1f986", lokkers=("1fabf", "1f9a2", "1f54a"), opl=o, aantal=(21, 27), totaal=66), 8, "Het zijn er {a}.",
  held="1f986", echt_plaats="Rosebush (Wales)", nieuws="Voor tweede kerstdag stond in dit dorp een eendenrace op het programma. Een eend inschrijven kostte één pond. De start was om twee uur bij de brug.",
  bron="Pembrokeshire Herald, 24 december 2026", url="https://pembrokeshire-herald.com/160451/rosebush-boxing-day-duck-race-2026/")
z("I", "Wie liegt?", "Balkarspel", "Kerstbal opgegeten", "Eén is eerlijk. Wie at de kerstbal?", "Roekoe. Vier jokkebrokken.",
  lambda s, o: v.liegt(s, koppen=("1f431", "1f430", "1f437", "1f42d", "1f98a"), opl=o, vlak="#C9DDCB"), 9, "{a} at de kerstbal.",
  held="1f436", echt_plaats="Bovenkarspel (Noord-Holland)", nieuws="Een labrador zag een glazen kerstbal aan voor eten. De dierenarts haalde de scherven eruit en de hond is er weer. Tip: hang glazen ballen hoog in de boom.",
  bron="NH Nieuws, 26 december 2026", url="https://www.nhnieuws.nl/nieuws/366885/kerstballen-etende-honden-katten-in-de-kerstboom-waar-op-te-letten-tijdens-kerst")
z("J", "Lucifers", "Guldhoven", "Prijs klopt niet", "Verleg 1 lucifer. Maak de som goed.", "Roekoe. Ik betaal in kruimels.",
  lambda s, o: v.lucifers(s, opl=o, vlak="#C7D9E8"), 71, "Zo klopt de som.",
  nieuws="Een beamer van ruim honderd jaar oud staat in de kringloopwinkel. Op het oude prijskaartje staat 45 gulden. Nu kost hij weer 45, maar dan in euro's.", **BEAMER)
if __name__ == "__main__":
    sys.exit(0 if bouw.bouw(HIER, L) else 1)
