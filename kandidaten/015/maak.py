"""Tien versies voor editie 015 (do 31-12-2026), tien soorten die gisteren niet in de keuze zaten.
Nieuw: gans() = zes gedraaide gansschaduwen; touwen() = Onderop met touw op ijs; takel() = Volg de draad boven een zwembad;
strand() = Doolhof in zandkleur; kwijt() = Wie was het? bij de gevonden voorwerpen.
Gebruik: python3 kandidaten/015/maak.py  (alles)  of  maak.py c f  (alleen die versies)"""
import pathlib, random, re, sys
HIER = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HIER.parent.parent / ".claude/skills/dagkrant/scripts"))
import bouw, duif2 as d, duif3 as t, duif4 as v
L = []
MID = '<b style="bottom:22px">{}</b></div>'
# plekken van een hap in de gans (deel van de maat, vanaf het midden) en hoe groot die hap is
HAP = {"snavel": (-.37, -.35, .16), "staart": (.37, .00, .19), "poot": (.17, .43, .20), "rug": (.06, -.17, .20)}


def takel(seed, opl=False):
    """Volg de draad als takeltouw boven een zwembad. Het goede touw kruist het vaakst."""
    oud = d.NACHT, d.sneeuw
    d.NACHT, d.sneeuw = "#5FA8C4", lambda *a: ""
    try: h, i = d.draad(seed, opl=opl, andere=("1f986", "1f332"), spook="1f40e", kr=(7, 9), ys=[d.SH - 178, 495, 395, 295, 196], hoek=18)
    finally: d.NACHT, d.sneeuw = oud
    h = h.replace("<i></i><i></i>", "").replace('fill="#F4E3A1"', 'fill="none" stroke-opacity="0"').replace('<circle cx="352" cy="52" r="29"', '<circle cx="352" cy="52" r="0"')
    for c in "ABC": h = h.replace(f"<b>{c}</b></div>", MID.format(c))
    if opl:  # op de oplossing hangt het paard er echt
        x = int(re.search(r'class="leeg goed" style="left:(\d+)px', h).group(1))
        h = re.sub(r'(<div class="leeg goed"[^>]*>).*?</b></div>', r"\1</div>", h, flags=re.S) + d.emo("1f40e", x, 92, 132)
    return h.replace(f'V{d.SH} H0Z" fill="{d.WIT}"', f'V{d.SH} H0Z" fill="#D9C9A6"'), i


def gans(seed, opl=False, doel="1fabf"):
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
    bg = (f'<svg class="bg" viewBox="0 0 {d.SW} {d.SH}"><rect width="{d.SW}" height="{d.SH}" fill="#BBD6E2"/><circle cx="66" cy="68" r="38" fill="#F4E3A1" stroke="{d.INK}" stroke-width="4"/>'
          f'<path d="M0 470 C120 450 220 480 330 462 C560 440 800 480 {d.SW} 460 V{d.SH} H0Z" fill="#EAF4F7" stroke="{d.INK}" stroke-width="4"/>'
          f'<g fill="none" stroke="#8FB6C6" stroke-width="5" stroke-linecap="round"><path d="M20 560 L90 590 L70 640 M90 590 L170 580 L230 620 M170 580 L190 530"/><path d="M60 700 L150 680 L260 710"/></g></svg>')
    rooster = f'<div style="position:absolute;right:16px;top:20px;width:642px;display:grid;grid-template-columns:repeat(3,{B}px);gap:62px 12px">{"".join(kaarten)}</div>'
    return bg + d.emo(doel, 160, 370, 240) + rooster, dict(antwoord="ABCDEF"[opties.index("goed")], uniek=opties.count("goed") == 1 and len(set(opties)) == 6,
                                                            soorten=dict(zip("ABCDEF", opties)), hoeken=hoeken, zin="de rest mist iets of is gespiegeld")


def touwen(seed, opl=False):
    h, i = v.onderop(seed, opl=opl, vlak="#CFE6EE")
    # gedraaid touw: een gestreepte streng over de gekleurde lijn
    h = re.sub(r'(<path d="([^"]+)" stroke="#[0-9A-Fa-f]{6}" stroke-width="23"/>)(?=</g>)',
               r'\1<path d="\2" stroke="#1A1A1A" stroke-opacity=".28" stroke-width="23" stroke-dasharray="5 15" stroke-linecap="butt"/>', h)
    return h, dict(i, zin=i["zin"].replace("stok", "touw"))


def strand(seed, opl=False):
    h, i = t.doolhof(seed, buit="1f30a", opl=opl)
    return h.replace('fill="#9CC27A"', 'fill="#B9BEC4"').replace('fill="#F4EFD8"', 'fill="#F6E6BE"').replace('stroke="#2F5A2A"', 'stroke="#8A5A3C"'), i


def kwijt(seed, opl=False):
    h, i = d.wie(seed, opl=opl, dader_kop="1f43b", alle_koppen=["1f98a", "1f436", "1f431", "1f437", "1f430", "1f42d", "1f43a"], zwaar=True)
    return h.replace("De deurbel zag:", "De baas had:"), i


def z(letter, techniek, plaats, kop, vraag, ballon, maak, seed, vraag2, **k):
    """vraag2 mag {a} (het antwoord) bevatten."""
    i = maak(seed, False)[1]
    L.append(dict(dict(nr=f"015-{letter}", techniek=techniek, plaats=plaats, kop=kop, vraag=vraag, ballon=ballon,
                       maak=lambda o: maak(seed, o), vraag2=vraag2.format(a=i.get("antwoord"))), **k))


DUIK = dict(bron="Omroep Lekstroom, 30 december 2026", echt_plaats="Houten (Utrecht)", url="https://omroeplekstroom.nl/nieuwjaarsduik-houten-maakt-zich-klaar-voor-25e-editie/")
PAARD = dict(bron="GelreNieuws, 25 december 2026", echt_plaats="Beek (Gelderland)", url="https://www.gelrenieuws.nl/2026/12/bijzondere-reddingsactie-op-eerste-kerstdag-paard-uit-zwembad-bevrijd.html")
GANS = dict(bron="KSNB Local4, 29 december 2026", echt_plaats="Grand Island (Nebraska, VS)", url="https://www.ksnblocal4.com/2026/12/30/grand-island-firefighters-rescue-goose-trapped-ice/")
z("A", "Rebus", "Bibberhouten", "Brr, het water in", "Welk woord staat hier?", "Roekoe. Eén plaatje ken je goed.",
  lambda s, o: v.rebus([("1f377", "WIJN", "-J"), ("2b50", "STER", "-S"), ("1f54a", "DUIF", "F=K")], "WINTERDUIK", opl=o, vlak="#2B5F7A"), 0, "Een winterduik!", ballon2="Roekoe. Ik hou mijn hoed op.", held="1f3ca",
  alt="Drie kaarten met een plaatje: een glas wijn, een ster en een duif. Onder elk plaatje staat welke letter weg moet of verandert. Daaronder tien lege vakjes.",
  nieuws="Op 1 januari springen mensen er voor de 25e keer in een koude plas. In 2003 deden 34 mensen mee, begin dit jaar waren het er 938. Na afloop is er soep.", **DUIK)
z("B", "Woordzoeker", "Plonshouten", "Muts op, plas in", "Welk woord staat er niet in?", "Roekoe. Zoek in alle richtingen.",
  lambda s, o: v.woordzoeker(s, woorden=("MUTS", "SOEP", "WORST", "PLONS", "VAANTJE", "STRAND", "BIBBER", "HANDDOEK"), opl=o), 3, "{a} ontbreekt.", held="1f3ca",
  alt="Een vierkant van tien bij tien letters. Rechts staan acht woorden: muts, soep, worst, plons, vaantje, strand, bibber en handdoek.",
  nieuws="Wie op 1 januari meedoet aan de duik krijgt een muts en een vaantje. Daarna is er soep met worst. Omkleden kan er niet: je kleren hang je over het hek.", **DUIK)
z("C", "Volg de draad", "Hinnikbeek", "Paard in het zwembad", "Aan welk touw hangt het paard?", "Roekoe. Eén touw tilt het paard op.",
  takel, 5, "Touw {a} tilt het paard op.", ballon2="Roekoe. Ik help wel duwen.", held="1f40e",
  alt="Drie touwen met de letters A, B en C kronkelen kriskras door elkaar omhoog. Bovenaan staan een eend, een boom en een lege plek voor het paard.",
  nieuws="Op eerste kerstdag stond een paard in een vol zwembad. Het kon er niet zelf uit. De brandweer liet het bad leegpompen, kwam met een takel en kreeg het op het droge.", **PAARD)
z("D", "Weegschaal", "Takelbeek", "Zwaar badgastje", "Hoeveel eenden houden dit recht?", "Roekoe. Drie schalen, één antwoord.",
  lambda s, o: v.weeg(s, items=("1f40e", "1f416", "1f410", "1f986"), opl=o), 6, "{a} eenden.", ballon2="Roekoe. Zwemmen kunnen ze wel.", held="1f986",
  alt="Vier weegschalen met paarden, varkens, geiten en eenden. Drie zijn in balans. Bij de vierde staat rechts een vraagteken bij een eend.",
  nieuws="Een paard belandde op eerste kerstdag in een zwembad. Hoe het daar kwam, is niet bekend. Brandweer, dierenarts en eigenaar haalden het er samen uit.", **PAARD)
z("E", "Doolhof", "Robventura", "Zeeleeuw verdwaald", "Welke weg leidt naar zee?", "Roekoe. Drie wegen lopen dood.",
  strand, 7, "Weg {a} leidt naar zee.", ballon2="Roekoe. En nu lekker zwemmen.", held="1f9ad", echt_plaats="Ventura (Californië, VS)",
  alt="Een doolhof in zandkleur met vier ingangen, A tot en met D. In het midden is een golf van de zee.",
  nieuws="Een jonge zeeleeuw liep voor zes uur 's ochtends over een parkeerplaats, vlak bij het verkeer. Agenten brachten hem met een hondenriem en een jasje terug naar het strand.",
  bron="UPI via Yahoo, 30 december 2026", url="https://www.yahoo.com/news/articles/look-sea-lion-pup-found-132609876.html")
z("F", "Schaduwspel", "Grand IJsland", "Gans zit vast", "Welke schaduw is van de gans?", "Roekoe. Draaien mag, spiegelen niet.",
  gans, 4, "Schaduw {a} past precies.", ballon2="Roekoe. De rest mist iets.", held="1fabf",
  alt="Links staat een witte gans op het ijs. Rechts staan zes zwarte schaduwen, allemaal anders gedraaid.",
  nieuws="Een gans zat vastgevroren op een vijver. Brandweerlieden in ijspakken braken het ijs om hem heen los. Na tien minuten stond hij aan de kant.", **GANS)
z("G", "Onderop", "Gans Island", "Touw in de knoop", "Welk touw ligt helemaal onderop?", "Roekoe. Kijk bij elke kruising.",
  touwen, 6, "Touw {a} ligt onderop.", held="1fabf",
  alt="Elf gekleurde touwen liggen kriskras over elkaar op het ijs. Elk touw heeft een letter.",
  nieuws="De brandweer redde met touwen een gans van dun ijs. Verschillende mensen hadden gebeld. De brandweercommandant hoorde dat het goed gaat met het dier.", **GANS)
z("H", "Spring mee", "Kraailumbia", "Bel 112, een wasbeer!", "Welke start komt bij de boom?", "Roekoe. Spring zo ver als er staat.",
  lambda s, o: v.spring(s, buit="1f333", opl=o, vlak="#A9B8D6"), 8, "Start {a} komt bij de boom.", held="1f99d", echt_plaats="British Columbia (Canada)",
  alt="Een veld van vijf bij zeven vakken. In elk vak staan een getal en een pijl; in één vak staat een boom. Vier vakken hebben een letter.",
  nieuws="Iemand belde het alarmnummer omdat een wasbeer achternagezeten werd door kraaien. Het staat in de top tien van vreemdste belletjes van 2026. Net als een oortje, kwijt in de bus.",
  bron="Global News, 29 december 2026", url="https://globalnews.ca/news/12209116/bc-top-10-worst-911-calls-2026/")
z("I", "Wie was het?", "Verlonden", "Kogelvis kwijt", "Van wie is de kogelvis?", "Roekoe. Ik ben alleen mijn kruimels kwijt.",
  kwijt, 2, "{a} is de baas.", held="1f421", echt_plaats="Londen (Engeland)",
  alt="Links vier plaatjes met een vinkje of een kruis: hoed, bril, strik en roos. Rechts acht dieren die een paar van die spullen dragen.",
  nieuws="In Londen kwamen in 2025 bijna 300.000 spullen binnen bij de gevonden voorwerpen. Daar waren 88 pruiken bij. Al tientallen jaren ligt er een opgezette kogelvis.",
  bron="The Telegraph via AOL, 28 december 2026", url="https://www.aol.co.uk/articles/dozens-wigs-puffer-fish-tfl-203319000.html")
z("J", "Welk stukje past?", "Tentschaijk", "Kamperen in de kou", "Welk stukje past in het gat?", "Roekoe. Let op de randen.",
  lambda s, o: t.stukje(s, decor=["26fa", "26fa", "1f332", "1f333", "1f525", "1f9e6", "1f43f", "1f986", "1f9e3", "26c4"], held="1f415", opl=o, achter="#DCE8CF"), 5, "Stukje {a} past.", ballon2="Roekoe. Mijn nest is ook buiten.", held="26fa", echt_plaats="Schaijk (Brabant)",
  alt="Een druk veld vol tenten, bomen, kampvuurtjes, sokken, sjaals, sneeuwpoppen, eekhoorns en eenden. Er zit een vierkant gat in. Eronder staan vier stukjes.",
  nieuws="Een camping met 75 plekken zit rond oud en nieuw helemaal vol. Eén gezin slaapt in een tipi met een kachel. Voordeel van de winter: er zijn geen muggen.",
  bron="Omroep Brabant, 29 december 2026", url="https://www.omroepbrabant.nl/nieuws/6041375/deze-camping-is-vol-in-de-winter-om-half-zeven-al-aan-het-zwemmen")
if __name__ == "__main__":
    sys.exit(0 if bouw.bouw(HIER, L) else 1)
