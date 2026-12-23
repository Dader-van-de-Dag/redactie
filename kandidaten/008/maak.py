"""Vijf opties voor editie 008 (do 24-12-2026), elk een andere speurtechniek, zwaarste niveau.
Alle vijf technieken zaten gisteravond niet in de vijf: Doolhof, Verschillen (nieuw, zeven stuks), Reken mee, Wie was het?, Volg de draad.
Gebruik: python3 kandidaten/008/maak.py  (vanuit de repo-root)"""
import asyncio, json, pathlib, shutil, sys
HIER = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HIER.parent.parent / ".claude/skills/dagkrant/scripts"))
import duif2 as d
import duif3 as t
d.varianten = lambda z: []
L = []
def z(**k): L.append(dict(k, dag=3, sterk=3))


def grot(seed, opl=False):
    """Doolhof als grot: aardkleuren in plaats van een heg."""
    h, info = t.doolhof(seed, buit="1f42e", opl=opl)
    return h.replace('fill="#9CC27A"', 'fill="#8C7A63"').replace('fill="#F4EFD8"', 'fill="#EFE0C2"').replace('stroke="#2F5A2A"', 'stroke="#5A4632"'), info


# Straat met de boom van het katje: achterste eerst.
STRAAT = [("maan", "1f319", 905, 92, 66, False), ("ster1", "2b50", 330, 66, 38, False), ("ster2", "2b50", 760, 76, 38, False),
          ("huis1", "1f3e0", 90, 226, 112, False), ("den1", "1f332", 190, 222, 96, False), ("huis2", "1f3e1", 292, 224, 108, False),
          ("huis3", "1f3e0", 742, 226, 112, True), ("vogel", "1f426", 762, 126, 44, False), ("ster3", "2b50", 640, 60, 34, False), ("den2", "1f332", 838, 224, 98, False), ("huis4", "1f3e1", 930, 226, 106, False),
          ("boom", "1f333", 520, 312, 268, False), ("kat", "1f408", 520, 140, 82, False),
          ("fiets", "1f6b2", 62, 344, 92, False), ("hond", "1f415", 176, 346, 84, False), ("brandweer", "1f692", 308, 346, 118, True),
          ("cadeau", "1f381", 606, 346, 60, False), ("pop", "26c4", 690, 344, 88, False), ("slee", "1f6f7", 794, 346, 78, False), ("auto", "1f697", 912, 348, 104, False)]
# Bewust kleine verschillen: vooral spiegelingen, niets groots dat verdwijnt.
VERSCHIL = {"kat": "weg", "huis2": "wissel", "huis3": "spiegel", "fiets": "spiegel", "vogel": "spiegel", "maan": "spiegel", "ster3": "weg"}
STRAAT_BG = f'''<svg class="bg" viewBox="0 0 {d.SW} 362"><rect width="{d.SW}" height="362" fill="#2B3F5C"/>
<path d="M0 214 C200 192 420 222 620 206 C800 194 900 212 {d.SW} 204 V362 H0Z" fill="#DCE6EA" stroke="{d.INK}" stroke-width="4"/>
<path d="M0 300 C240 286 480 306 720 294 C860 288 930 298 {d.SW} 294 V362 H0Z" fill="{d.WIT}" stroke="{d.INK}" stroke-width="4"/></svg>'''


def boomkat(seed, opl=False):
    return t.verschillen(seed, STRAAT, STRAAT_BG, {"huis2": "1f3e0"}, vast=VERSCHIL, aantal=7, opl=opl)


def kaartdief(seed, opl=False):
    h, info = d.wie(seed, opl=opl, dader_kop="1f431", zwaar=True)
    return h.replace("De deurbel zag:", "De postbus zag:"), info


def woldraad(seed, opl=False):
    """Volg de draad met kale wollen draden: geen stopcontacten onderaan."""
    h, info = d.draad(seed, opl=opl, andere=("1f3e0", "1f415"), spook="1f411", kr=(7, 9), ys=[d.SH - 178, 495, 395, 295, 196], hoek=18)
    return h.replace("<i></i><i></i>", ""), info


z(nr="008-A", techniek="Doolhof", plaats="Diepson", kop="Kalf vindt grot", vraag="Welke ingang leidt naar het kalf?",
  ballon="Roekoe. Eén gang loopt door.", ballon2="Roekoe. Mijn hoed is stoffig.", vraag2=None,
  maak=lambda o: grot(SEED_A, o), held="1f42e",
  echt_plaats="Dickson County (VS)", nieuws="Een kalf zakte weg in een gat in de grond. Een redder klom erachteraan en vond het dier in een kamertje boven een grote grot. Het kalf is weer bij zijn moeder.",
  bron="WSMV, 22 december 2026", url="https://www.wsmv.com/2026/12/22/rescue-crews-uncover-underground-cavern-while-rescuing-calf-sinkhole-middle-tennessee/")
z(nr="008-B", techniek="Verschillen", plaats="Miaunton", kop="Kat uit de boom", vraag="Zoek de 7 verschillen.",
  ballon="Roekoe. Eén is de zaak zelf.", ballon2="Roekoe. De kat is eruit!", vraag2="Deze 7 dingen zijn anders.",
  maak=lambda o: boomkat(SEED_B, o), held="1f408",
  echt_plaats="Taunton (Engeland)", nieuws="Een jonge kat zat meer dan een dag hoog in een boom. Een ladder kon er niet tegenaan, dus kwam de brandweer met een hoogwerker. Hij is weer bij zijn baas.",
  bron="UPI, 23 december 2026", url="https://www.upi.com/Odd_News/2026/12/23/devon-and-somerset-taunton-kitten-tree/4271798038062")
z(nr="008-C", techniek="Reken mee", plaats="Zwijntelre", kop="Appel voor je varken", vraag="Wat hoort op het vraagteken?",
  ballon="Roekoe. Tel elke tegel goed.", ballon2=None, vraag2=None,
  maak=lambda o: t.reken(SEED_C, items=("1f437", "1f34e", "1f4f7"), opl=o), held="1f437",
  echt_plaats="Wintelre (Brabant)", nieuws="Op een boerderij gooi je via een website een appel naar de varkens. Een machine schiet hem weg en een webcam kijkt mee. In anderhalf uur vlogen er ruim honderd.",
  bron="Omroep Brabant, 22 december 2026", url="https://www.omroepbrabant.nl/nieuws/6040381/via-een-site-appels-gooien-naar-varkens-in-wintelre-kan-het")
z(nr="008-D", techniek="Wie was het?", plaats="Kaartlaasga", kop="Kaart van wie?", vraag="Wie stuurt de kerstkaarten?",
  ballon="Roekoe. Streep weg wie niet past.",
  maak=lambda o: kaartdief(SEED_D, o), held="1f48c",
  echt_plaats="Sint Nicolaasga (Friesland)", nieuws="Al zo'n acht jaar krijgen mensen in het dorp een kerstkaart van een stel dat niemand kent. Meestal valt hij rond 24 december op de mat. Wie het zijn, weet nog niemand.",
  bron="De Sint Nykster, 20 december 2026", url="https://www.desintnykster.nl/nieuws/7335-geheimzinnige-kerstkaarten-sint-nyk-halen-landelijke-televisie")
z(nr="008-E", techniek="Volg de draad", plaats="Dolendrecht", kop="Elf schapen zoek", vraag="Welke draad loopt naar het schaap?",
  ballon="Roekoe. Volg de wol.", ballon2="Roekoe. Nu nog tien.", vraag2=None,
  maak=lambda o: woldraad(SEED_E, o), held="1f411",
  echt_plaats="Dordrecht", nieuws="In de binnenstad zijn elf schapen 'ontsnapt'. Het is een speurspel: je zoekt ze met de camera van je telefoon. Het kan nog tot en met 3 januari.",
  bron="RTV Dordrecht, 11 december 2026", url="https://www.rtvdordrecht.nl/nieuws/schapen-zoeken-tijdens-de-dordtse-decemberdagen")
SEED_A, SEED_B, SEED_C, SEED_D, SEED_E = 11, 2, 20, 22, 3
for zz in L:
    i = zz["maak"](False)[1]
    if zz["nr"].endswith("A"): zz["vraag2"] = f"Ingang {i['antwoord']} loopt helemaal door."
    if zz["nr"].endswith("C"): zz["vraag2"] = f"{i['antwoord']}! Keer gaat vóór plus."; zz["ballon2"] = f"Roekoe. {i['zin']}."
    if zz["nr"].endswith("E"): zz["vraag2"] = f"Draad {i['antwoord']} loopt naar het schaap."

if __name__ == "__main__":
    tmp = HIER / "_render"
    for r in asyncio.run(d.render(str(tmp), L, None)): print(r)
    for zz in L:
        letter = zz["nr"][-1].lower(); doel = HIER / letter
        doel.mkdir(exist_ok=True)
        for f in doel.glob("*.jpg"): f.unlink()
        for f in sorted(tmp.glob(f"{zz['nr']}-*.jpg")):
            f.rename(doel / f.name.replace(zz["nr"] + "-", ""))
        info = {k: zz[k] for k in ("techniek", "plaats", "kop", "echt_plaats", "nieuws", "bron", "url")}
        info["vraag"] = zz["vraag"]; _, extra = zz["maak"](False)
        info["controle"] = {k: (list(v) if isinstance(v, tuple) else v) for k, v in extra.items() if k not in ("indeling", "doel")}
        json.dump(info, open(doel / "info.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    shutil.rmtree(tmp)
