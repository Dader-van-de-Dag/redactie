"""Tien versies voor editie 017 (za 2-1-2027), tien soorten die gisteren niet in de keuze zaten.
Nieuw: klomp() = zes gedraaide klompschaduwen (eigen tekening klomp.svg); mutsen = Tel mee met eigen tekeningen; kabel() = Volg de draad
met een vis aan een hijskraan; balken() = Onderop met houten balken; zagen() = Wie was het? bij een verdwenen beeld.
Gebruik: python3 kandidaten/017/maak.py  (alles)  of  maak.py c f  (alleen die versies)"""
import pathlib, random, re, sys
HIER = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HIER.parent.parent / ".claude/skills/dagkrant/scripts"))
import bouw, duif2 as d, duif4 as v
L = []
MID = '<b style="bottom:22px">{}</b></div>'
# plekken van een hap in de klomp (deel van de maat, vanaf het midden) en hoe groot die hap is
HAP = {"neus": (.47, -.20, .17), "hiel": (-.45, -.20, .18), "zool": (.20, .29, .19), "wreef": (.12, -.20, .17)}


def klomp(seed, opl=False, doel="klomp"):
    """Zwaar schaduwspel: één schaduw klopt, één is gespiegeld, vier missen een stukje. Alles is gedraaid."""
    r = random.Random(seed)
    opties = ["goed", "spiegel"] + list(HAP); r.shuffle(opties)
    hoeken = r.sample([20, 75, 130, 195, 250, 310], 6)
    S, B, H, kaarten = 188, 206, 322, []
    for i, (w, hk) in enumerate(zip(opties, hoeken)):
        fig = d.emo(doel, S / 2, S / 2, S, ink=0, flip=(w == "spiegel"), style="filter:brightness(0);")
        if w in HAP:
            hx, hy, m = HAP[w]; m *= S
            fig += f'<i class="hap" style="left:{S / 2 + hx * S:.0f}px;top:{S / 2 + hy * S:.0f}px;width:{m:.0f}px;height:{m:.0f}px;margin:-{m / 2:.0f}px 0 0 -{m / 2:.0f}px"></i>'
        cls = "schim" + ((" goed" if w == "goed" else " fout") if opl else "")
        kaarten.append(f'<div class="{cls}" style="width:{B}px;height:{H - 40}px"><div class="binnen"><div style="position:absolute;left:{(B - 12 - S) / 2:.0f}px;top:28px;width:{S}px;height:{S}px;transform:rotate({hk}deg)">{fig}</div></div><b class="letter">{"ABCDEF"[i]}</b></div>')
    bg = (f'<svg class="bg" viewBox="0 0 {d.SW} {d.SH}"><rect width="{d.SW}" height="{d.SH}" fill="#BBD6E2"/><circle cx="66" cy="68" r="38" fill="#F4C430" stroke="{d.INK}" stroke-width="4"/>'
          f'<path d="M0 470 C160 448 330 478 520 458 C700 442 850 474 {d.SW} 456 V{d.SH} H0Z" fill="#9CC27A" stroke="{d.INK}" stroke-width="4"/></svg>')
    rooster = f'<div style="position:absolute;right:16px;top:20px;width:642px;display:grid;grid-template-columns:repeat(3,{B}px);gap:62px 12px">{"".join(kaarten)}</div>'
    return bg + d.emo(doel, 162, 372, 284) + rooster, dict(antwoord="ABCDEF"[opties.index("goed")], uniek=opties.count("goed") == 1 and len(set(opties)) == 6,
                                                          soorten=dict(zip("ABCDEF", opties)), hoeken=hoeken, zin="de rest mist iets of is gespiegeld")


def kabel(seed, opl=False):
    """Volg de draad als hijskabels in de nacht. De goede kabel kruist het vaakst."""
    h, i = d.draad(seed, opl=opl, andere=("1f9c0", "1f952"), spook="1f41f", kr=(7, 9), ys=[d.SH - 178, 495, 395, 295, 196], hoek=18)
    h = h.replace("<i></i><i></i>", "").replace('fill="#F4E3A1"', 'fill="none" stroke-opacity="0"').replace('<circle cx="352" cy="52" r="29"', '<circle cx="352" cy="52" r="0"')
    for c in "ABC": h = h.replace(f"<b>{c}</b></div>", MID.format(c))
    if opl:  # op de oplossing hangt de vis er echt
        x = int(re.search(r'class="leeg goed" style="left:(\d+)px', h).group(1))
        h = re.sub(r'(<div class="leeg goed"[^>]*>).*?</b></div>', r"\1</div>", h, flags=re.S) + d.emo("1f41f", x, 92, 132)
    return h.replace(f'V{d.SH} H0Z" fill="{d.WIT}"', f'V{d.SH} H0Z" fill="#5FA0B8"'), i


def balken(seed, opl=False):
    h, i = v.onderop(seed, opl=opl, vlak="#EAD9A0")
    h = re.sub(r'(<path d="([^"]+)" stroke="#[0-9A-Fa-f]{6}" stroke-width="23"/>)(?=</g>)',   # houtnerf
               r'\1<path d="\2" stroke="#1A1A1A" stroke-opacity=".3" stroke-width="3" stroke-dasharray="46 16 12 16" transform="translate(0 4)"/>', h)
    return h, dict(i, zin=i["zin"].replace("stok", "balk"))


def zagen(seed, opl=False):
    h, i = d.wie(seed, opl=opl, dader_kop="1f437", alle_koppen=["1f98a", "1f436", "1f431", "1f43b", "1f430", "1f42d", "1f43a", "1f42e"], zwaar=True)
    return h.replace("De deurbel zag:", "Iemand zag:"), i


def z(letter, techniek, plaats, kop, vraag, ballon, maak, seed, vraag2, **k):
    """vraag2 mag {a} (het antwoord) bevatten."""
    i = maak(seed, False)[1]
    L.append(dict(dict(nr=f"017-{letter}", techniek=techniek, plaats=plaats, kop=kop, vraag=vraag, ballon=ballon,
                       maak=lambda o: maak(seed, o), vraag2=vraag2.format(a=i.get("antwoord"))), **k))


KLOMP = dict(bron="1Twente en De Kop, 31 december 2026", held="klomp", url="https://www.dekopvan.nl/westerveld/westerveld/571713/wereldnieuws-in-vledder-grootste-klomp-ter-wereld-belandt-bij-oudejaarsvereniging-de-oliebol")
VIS = dict(bron="WTOL via Yahoo, 31 december 2026", echt_plaats="Port Clinton (Ohio, VS)", held="1f41f", url="https://www.yahoo.com/lifestyle/food-drink/articles/port-clinton-headlines-annual-walleye-231512771.html")
z("A", "Schaduwspel", "Klompenter", "Reuzenklomp foetsie", "Welke schaduw is van de klomp?", "Roekoe. Draaien mag, spiegelen niet.",
  klomp, 1, "Schaduw {a} past precies.", ballon2="Roekoe. De rest mist iets.", echt_plaats="Enter (Overijssel)",
  alt="Links staat een grote gele klomp met rode strepen in het gras. Rechts staan zes zwarte schaduwen van een klomp, allemaal anders gedraaid.",
  nieuws="Een klomp van ruim vier meter verdween uit het dorp. Op oudejaarsavond dook hij op in Vledder, in Drenthe. Het was een stunt van een oudejaarsvereniging.", **KLOMP)
z("B", "Wie liegt?", "Klikledder", "Wie trok hem aan?", "Eén is eerlijk. Wie nam de klomp?", "Roekoe. Vier van de vijf liegen.",
  lambda s, o: v.liegt(s, koppen=("1f42e", "1f436", "1f98a", "1f430", "1f43b"), opl=o, vlak="#CFE0C3"), 3, "Het was {a}.", ballon2="Roekoe. Nu de andere klomp nog.", echt_plaats="Vledder (Drenthe)",
  alt="Vijf dieren onder elkaar met de letters A tot en met E: een koe, een hond, een vos, een konijn en een beer. Naast elk dier staat wat het zegt.",
  nieuws="Een oudejaarsvereniging haalde de reuzenklomp van Enter naar Vledder. Een kleinere klomp kwam mee. Hoe ze dat deden, was op oudejaarsavond nog een raadsel.", **KLOMP)
z("C", "Tel mee", "Koudeveningen", "Met z'n allen de zee in", "Hoeveel oranje mutsen met bol?", "Roekoe. Geen bol? Telt niet.",
  lambda s, o: v.tel(s, doel="muts-oranje-bol", lokkers=("muts-oranje", "muts-blauw-bol"), opl=o, vlak="#8EC3D6"), 16, "{a} oranje mutsen met bol.", ballon2="Roekoe. Ik hou mijn hoed op.", held="muts-oranje-bol", echt_plaats="Scheveningen",
  alt="Een veld vol mutsen door elkaar: oranje met een witte bol, oranje zonder bol en blauw met een witte bol.",
  nieuws="Op 1 januari renden hier 10.000 mensen de zee in. Het water was 8 graden. In heel Nederland deden er zo'n 56.000 mee aan een nieuwjaarsduik.",
  bron="RN Online, 1 januari 2027", url="https://rnonline.nl/2027/01/01/meer-dan-68-duizend-deelnemers-aan-unox-nieuwjaarsduiken-wereldwijd/")
z("D", "Volg de draad", "Port Vislinton", "Vis aan de kabel", "Aan welke kabel hangt de vis?", "Roekoe. Volg hem met je vinger.",
  kabel, 2, "Kabel {a} houdt de vis vast.", ballon2="Roekoe. Rustig laten zakken.",
  alt="Drie kabels met de letters A, B en C kronkelen door elkaar omhoog. Bovenaan hangen een stuk kaas, een augurk en een lege plek voor de vis.",
  nieuws="Andere steden laten met oud en nieuw een bal zakken. Hier is het een vis van zes meter, al voor het 31e jaar. Om middernacht is hij beneden.", **VIS)
z("E", "Weegschaal", "Port Klinkilo", "Vis van 300 kilo", "Hoeveel visjes houden dit recht?", "Roekoe. Drie schalen, één antwoord.",
  lambda s, o: v.weeg(s, items=("1f41f", "1f9a6", "1f986", "1f420"), opl=o), 10, "{a} visjes.", ballon2="Roekoe. Ik weeg niks. Bijna niks.",
  alt="Vier weegschalen met grote vissen, otters, eenden en kleine gele visjes. Drie zijn in balans. Bij de vierde staat rechts een vraagteken.",
  nieuws="De vis die hier op oudejaarsavond omlaag zakt, is van glasvezel en weegt bijna 300 kilo. Hij begint op 24 meter hoogte.", **VIS)
z("F", "Spring mee", "IJslaramie", "Paarden vast in het ijs", "Welke start komt bij het paard?", "Roekoe. Spring zo ver als er staat.",
  lambda s, o: v.spring(s, buit="1f40e", opl=o, vlak="#8EC3D6"), 5, "Start {a} komt bij het paard.", ballon2="Roekoe. En nu samen terug.", held="1f40e", echt_plaats="Laramie (Wyoming, VS)",
  alt="Een veld van vijf bij zeven ijsschotsen. Op elke schots staan een getal en een pijl; op één schots staat een paard. Vier schotsen hebben een letter.",
  nieuws="Twee paarden stonden vast in een bevroren meer. Vrijwilligers hakten het ijs open met bijlen en hielpen ze naar de kant. Daar draafden ze zo weg.",
  bron="Cowboy State Daily, 29 december 2026", url="https://cowboystatedaily.com/2026/12/29/volunteers-grab-axes-to-free-two-horses-trapped-in-icy-lake-near-laramie/")
z("G", "Onderop", "Wasbeerhorn", "Schuur voor wasberen", "Welke balk ligt helemaal onderop?", "Roekoe. Kijk bij elke kruising.",
  balken, 9, "Balk {a} ligt onderop.", ballon2="Roekoe. Die kan als laatste weg.", held="1f99d", echt_plaats="Nordhorn (Duitsland)",
  alt="Elf gekleurde balken liggen kriskras over elkaar op stro. Elke balk heeft een letter.",
  nieuws="Tien wasberen krijgen een schuur van zo'n 150 jaar oud. Die stond eerst in een andere wijk. Hij is afgebroken en in de dierentuin weer opgebouwd.",
  bron="ZooFlits, 1 januari 2027", url="https://zooflits.nl/wasberen-nemen-boerderij-over-in-nieuw-verblijf-vlak-over-de-nederlandse-grens/")
z("H", "Patroon", "Pootlinden", "Logeren zonder knallen", "Wat hoort op het vraagteken?", "Roekoe. Let op dier, kleur en aantal.",
  lambda s, o: v.patroon(s, items=("1f436", "1f430", "1f431"), opl=o), 6, "{a} hoort op het vraagteken.", ballon2="Roekoe. Alle drie de regels kloppen.", held="1f436", echt_plaats="Linden (Brabant)",
  alt="Een vierkant van drie bij drie vakken met honden, konijnen en katten in wisselende aantallen en kleuren. Het laatste vak is een vraagteken. Rechts staan zes antwoorden.",
  nieuws="Op een vakantiepark zonder vuurwerk logeerden met oud en nieuw 71 huisdieren. Normaal zijn het er tien tot twintig. Honden kregen een pakketje met een kauwstaaf.",
  bron="Omroep Brabant, 31 december 2026", url="https://www.omroepbrabant.nl/nieuws/6041717/vuurwerkvrij-vakantiepark-is-huisdierenparadijs-hij-leeft-als-een-prins")
z("I", "Wie was het?", "Nooitgejat", "Beeld kwijt, bordje terug", "Wie nam het beeld mee?", "Roekoe. Vier dingen moeten kloppen.",
  zagen, 7, "{a} was het.", ballon2="Roekoe. Breng maar terug.", held="1f5ff", echt_plaats="Nooitgedacht (Drenthe)",
  alt="Links vier plaatjes met een vinkje of een kruis: hoed, bril, strik en roos. Rechts acht dieren die een paar van die spullen dragen.",
  nieuws="Van een vakantiepark verdween een bronzen beeld van ruim twee meter. Er stond een bord: geen vuurwerk, dus wij zijn vertrokken. Het park hoopte op een oudejaarsstunt.",
  bron="Nationale Recreatiegids, 31 december 2026", url="https://www.nationalerecreatiegids.nl/accommodaties/bronzen-kunstwerk-verdwijnt-van-vakantiepark-hof-van-saksen-in-nooitgedacht/")
z("J", "Kaats de straal", "Minneapoepis", "Poep en plas in lampjes", "Waar komt de straal eruit?", "Roekoe. Ik bedoel de lichtstraal.",
  lambda s, o: v.straal(s, bron="1f4a1", opl=o, min_kaats=11), 12, "Bij {a} komt hij eruit.", ballon2="Roekoe. Netjes gemikt.", held="1f6bd", echt_plaats="Minneapolis (Minnesota, VS)",
  alt="Een donker veld van zeven bij zeven vakken met schuine spiegels. Links brandt een lamp. Rondom staan zes letters.",
  nieuws="Een gezin zet elke kerst dezelfde woorden in lichtslangen op het hek: Poo Poo Pee Pee. De eerste keer, in 2021, stond er 'farts'. Dat zijn scheten.",
  bron="MPR News, 24 december 2026", url="https://mprnews.org/story/2026/12/24/northeast-minneapolis-poo-poo-pee-pee-house-goes-viral-for-holiday-lights")
if __name__ == "__main__":
    sys.exit(0 if bouw.bouw(HIER, L) else 1)
