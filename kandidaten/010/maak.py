"""Vijf opties voor editie 010 (za 26-12-2026, tweede kerstdag), elk een andere speurtechniek, zwaarste niveau.
Geen van de vijf technieken zat gisteravond in de vijf. Nieuw in duif3.py: beeldcode() (code zonder sleutel) en kubus() (bouwplaat vouwen).
Gebruik: python3 kandidaten/010/maak.py  (vanuit de repo-root)"""
import asyncio, json, pathlib, shutil, sys
HIER = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HIER.parent.parent / ".claude/skills/dagkrant/scripts"))
import duif2 as d
import duif3 as t
d.varianten = lambda z: []
L = []
def z(**k): L.append(dict(k, dag=5, sterk=3))

# Olifantenverblijf: achterste eerst.
STAL = [("ster", "2b50", 640, 62, 40, False), ("maan", "1f319", 900, 96, 70, False), ("vogel", "1f426", 330, 92, 50, False),
        ("schuur", "1f3e1", 84, 214, 116, False), ("den1", "1f332", 206, 212, 96, False), ("loof", "1f333", 318, 212, 92, False),
        ("den2", "1f332", 640, 210, 90, False), ("huis", "1f3e0", 746, 212, 108, False), ("loof2", "1f333", 926, 212, 100, False),
        ("boom", "1f384", 492, 318, 262, False), ("app_b", "1f34e", 456, 218, 36, False), ("wor_b", "1f955", 520, 256, 42, False), ("pap_b", "1fad1", 478, 292, 40, False),
        ("groot", "1f418", 214, 332, 178, True), ("groot2", "1f418", 786, 330, 170, False), ("klein", "1f418", 372, 346, 92, True),
        ("wortel", "1f955", 74, 346, 58, False), ("appel", "1f34e", 306, 350, 44, False), ("paprika", "1fad1", 600, 350, 54, False), ("wortel2", "1f955", 664, 352, 54, True), ("emmer", "1f381", 926, 348, 62, False)]
VERSCHIL = {"klein": "spiegel", "wor_b": "spiegel", "maan": "spiegel", "app_b": "wissel", "paprika": "wissel", "ster": "weg", "loof": "wissel"}
STAL_BG = f'''<svg class="bg" viewBox="0 0 {d.SW} 362"><rect width="{d.SW}" height="362" fill="#2B3F5C"/>
<path d="M0 204 C200 186 420 212 620 196 C800 186 900 204 {d.SW} 196 V362 H0Z" fill="#A9BF86" stroke="{d.INK}" stroke-width="4"/>
<path d="M0 290 C240 276 480 298 720 284 C860 278 930 290 {d.SW} 286 V362 H0Z" fill="#D9C08C" stroke="{d.INK}" stroke-width="4"/></svg>'''


def stal(seed, opl=False):
    return t.verschillen(seed, STAL, STAL_BG, {"app_b": "1f345", "paprika": "1f34e", "loof": "1f332"}, vast=VERSCHIL, aantal=7, opl=opl, labels=("foto 1", "foto 2"))


def tuinen(seed, opl=False):
    h, info = t.wiewoont(seed, dingen=("1f385", "26c4", "1f384", "1f6f7"), opl=opl)
    return h.replace("ligt naast", "staat naast").replace("ligt aan de rand", "staat aan de rand"), info


def touw(seed, opl=False):
    h, info = d.draad(seed, opl=opl, andere=("1f332", "1f3e0"), spook="1f98c", kr=(7, 9), ys=[d.SH - 178, 495, 395, 295, 196], hoek=18)
    return h.replace("<i></i><i></i>", "").replace("#F2E3B3", "#D9A95F"), info


z(nr="010-A", techniek="Verschillen", plaats="Hapvarenbeek", kop="Boom opgegeten", vraag="Zoek de 7 verschillen.",
  ballon="Roekoe. Slurf telt mee.", ballon2="Roekoe. Ik kreeg geen kruimel.", vraag2="Deze 7 dingen zijn anders.",
  maak=lambda o: stal(SEED_A, o), held="1f418",
  echt_plaats="Hilvarenbeek (Brabant)", nieuws="De olifanten van een safaripark kregen op eerste kerstdag een kerstdiner. Op het menu: kerstbomen vol paprika, appel en wortel. Tak voor tak ging alles op.",
  bron="Omroep Brabant, 25 december 2026", url="https://www.omroepbrabant.nl/nieuws/6040958/olifanten-vieren-kerst-met-bijzonder-feestmaal-dit-staat-er-op-het-menu")
z(nr="010-B", techniek="Wie woont waar?", plaats="Kerstkilder", kop="Steel de kerstman", vraag="Bij welk huis staat de kerstman?",
  ballon="Roekoe. Alle tips kloppen.", ballon2="Roekoe. Tot vannacht, dan.", vraag2=None,
  maak=lambda o: tuinen(SEED_B, o), held="1f385",
  echt_plaats="Kilder (Gelderland)", nieuws="In dit dorp mag je de kerstman stelen. De opblaaspop verhuist 's nachts van tuin naar tuin. Wie hem op nieuwjaarsdag om 9 uur heeft staan, wint een prijs.",
  bron="Omroep Gelderland, 22 december 2026", url="https://www.gld.nl/nieuws/8560759/dit-dorp-is-in-de-ban-van-de-gestolen-kerstman")
z(nr="010-C", techniek="Volg de draad", plaats="Knogden", kop="Hert in de knoop", vraag="Welk touw zit aan het hert vast?",
  ballon="Roekoe. Volg het touw.", ballon2="Roekoe. Opzij, hij komt los!", vraag2=None,
  maak=lambda o: touw(SEED_C, o), held="1f98c",
  echt_plaats="Ogden (VS)", nieuws="Een hert zat met zijn gewei vast in een touw aan een boom. Agenten kwamen helpen, maar het hert trok zich zelf los. Het rende twee agenten omver. Die konden erom lachen.",
  bron="KUTV, 24 december 2026", url="https://kutv.com/news/local/deer-knocks-over-two-ogden-police-officers-after-freeing-itself-from-rope")
z(nr="010-D", techniek="Kraak de code", plaats="San Koek Obispo", kop="Koek terug", vraag="Wat zat er bij de koek?",
  ballon="Roekoe. Geen sleutel. Kijk naar de plaatjes.", ballon2="Roekoe. Het rijmde zelfs.", vraag2="G-E-D-I-C-H-T: een gedicht.",
  maak=lambda o: t.beeldcode(SEED_D, opl=o), held="1f36a",
  echt_plaats="San Luis Obispo (VS)", nieuws="Uit een brouwerij verdween een peperkoekman van bijna twee meter. Hij kwam terug per post, in twee stukken. Erbij: duizend dollar en een gedicht om sorry te zeggen.",
  bron="Parade, 23 december 2026", url="https://parade.com/news/stolen-6-foot-gingerbread-man-returned-with-1000-and-an-apology-poem")
z(nr="010-E", techniek="Kubus", plaats="Kubokio", kop="Sneller dan een knipoog", vraag="Welke kubus vouw je hiervan?",
  ballon="Roekoe. Vouw in je hoofd.", ballon2="Roekoe. De robot was sneller.", vraag2=None,
  maak=lambda o: t.kubus(SEED_E, opl=o), held="1f916",
  echt_plaats="Tokio (Japan)", nieuws="Een Japanse robot loste een puzzelkubus op in 0,081 seconde. Dat is een wereldrecord. Het oude stond op 0,103 seconde. Knipperen met je ogen duurt langer.",
  bron="Mitsubishi Electric, 1 december 2026", url="https://finance.yahoo.com/technology/articles/mitsubishi-electric-reclaims-guinness-world-024100144.html")
SEED_A, SEED_B, SEED_C, SEED_D, SEED_E = 1, 103, 23, 4, 5
for zz in L:
    i = zz["maak"](False)[1]
    if zz["nr"].endswith("B"): zz["vraag2"] = f"Huis {i['antwoord']}. Daar staat hij."
    if zz["nr"].endswith("C"): zz["vraag2"] = f"Touw {i['antwoord']} zit aan het hert."
    if zz["nr"].endswith("E"): zz["vraag2"] = f"Kubus {i['antwoord']} klopt aan alle kanten."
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
