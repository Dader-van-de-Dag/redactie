"""Vijf opties voor editie 004 (zo 20-12-2026), elk een andere speurtechniek, zwaarste niveau.
Drie technieken die gisteravond niet in de tien zaten: Echt of nep? (zondag), Schaduwspel, Eén is anders.
Gebruik: python3 kandidaten/004/maak.py  (vanuit de repo-root)"""
import asyncio, json, pathlib, random, shutil, sys
HIER = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HIER.parent.parent / ".claude/skills/dagkrant/scripts"))
import duif2 as d
import duif3 as t
d.varianten = lambda z: []
for regel in open(HIER.parent.parent / ".claude/skills/dagkrant/scripts/_maten.txt"):
    c, sx, sy, kx, ky = regel.replace("(", "").replace(")", "").replace(",", "").split()
    d.FIGUUR[c] = dict(kruin=(float(kx), float(ky)), staart=(float(sx) - .03, float(sy)))
L = []
def z(**k): L.append(dict(k, dag=6, sterk=3))


def schaduw_tuin(seed, opl):
    d.FIGUUR["1f98c"]["staart"] = (-.36, -.40)  # hertenkop heeft geen staart: de hap gaat uit het linkergewei
    """Schaduwspel in een besneeuwde voortuin bij nacht in plaats van het tankstation."""
    h, info = d.schaduw(seed, opl=opl, doel="1f98c", ander="1f410")
    h = h.replace('fill="#E9B44C"', 'fill="#2B3F5C"').replace('fill="#F7E3A6"', 'fill="#F4E9C8"').replace('fill="#B9A27A"', f'fill="{d.WIT}"')
    h = h.replace("/26fd.svg", "/1f3e0.svg")
    return h, info


def kudde(seed, opl=False, kol=9, rij=8, schaap="1f411", ander="1f411"):
    """Eén is anders: een kudde van 72 schapen die allemaal dezelfde kant op lopen, op één na."""
    r = random.Random(seed)
    doel = (r.randrange(1, rij - 1), r.randrange(1, kol - 1))
    cw, ch = d.SW / kol, (d.SH - 16) / rij
    s = min(cw * .92, ch * 1.08)
    gras = f'<svg class="bg" viewBox="0 0 {d.SW} {d.SH}"><rect width="{d.SW}" height="{d.SH}" fill="#A9CF7A"/>' + "".join(
        f'<path d="M{r.uniform(0, d.SW):.0f} {r.uniform(0, d.SH):.0f} l6 -16 l6 16" fill="none" stroke="#7FAE55" stroke-width="4" stroke-linecap="round"/>' for _ in range(70)) + "</svg>"
    uit = [gras]; plek = None
    for y in range(rij):
        for x in range(kol):
            is_doel = (y, x) == doel
            cx = cw * (x + .5) + r.uniform(-9, 9) + (12 if y % 2 else -12)
            cy = 8 + ch * (y + .5) + r.uniform(-5, 5)
            cls = "" if is_doel or not opl else "dim"
            uit.append(d.emo(ander if is_doel else schaap, cx, cy, s * r.uniform(.9, 1.05), flip=is_doel, rot=r.uniform(-12, 12), cls=cls))
            if is_doel: plek = (cx, cy)
    if opl: uit.append(d.cirkel(plek[0], plek[1], s * .62, s * .58))
    return "".join(uit), dict(aantal=kol * rij, uniek=True, plek=doel, maat_op_telefoon=round(s * 390 / 1080))


z(nr="004-A", techniek="Echt of nep?", plaats="Zondag", kop="Echt of verzonnen?", vraag="Welke kop heb ik verzonnen?",
  ballon="Roekoe. Twee zijn echt gebeurd.", ballon2="Roekoe. Die uil bestaat niet.",
  maak=lambda o: d.koppen3(12, [("1f9ad", "Zeeleeuw van 150 kilo dut op tuinbank"), ("1f402", "Stier drie dagen op de vlucht voor rodeo")],
                           ("1f989", "Uil checkt in bij hotel, blijft drie nachten"), opl=o), held="1f989",
  echt_plaats="Brentwood en Middleborough (VS)", nieuws="", soort="eon",
  echt=[("1f9ad", "Zeeleeuw van 150 kilo liep over een snelweg en ging liggen op een tuinbank.", "SFGATE, 18 december 2026", "https://www.yahoo.com/news/articles/unbothered-330-pound-sea-lion-022634399.html"),
        ("1f402", "Stier van 450 kilo ontsnapte uit een rodeo-arena en zwierf drie dagen rond.", "NBC Boston, 16 december 2026", "https://www.nbcboston.com/news/local/runaway-bull-wrangled-in-rochester-days-after-escape-in-middleborough/4065303/")],
  bron="SFGATE 18-12 en NBC Boston 16-12-2026", url="https://www.yahoo.com/news/articles/unbothered-330-pound-sea-lion-022634399.html")
z(nr="004-B", techniek="Schaduwspel", plaats="Hertalbergen", kop="Kersthert weg", vraag="Welke schaduw is van het hert?",
  ballon="Roekoe. Let goed op het gewei.", ballon2="Roekoe. Geen hoed, gewei heel.", vraag2="Deze schaduw past precies.",
  maak=lambda o: schaduw_tuin(SEED_B, o), held="1f98c",
  echt_plaats="Albergen (Overijssel)", nieuws="Uit een voortuin verdween een verlicht kersthert van drie meter. Het gezin had hem de naam Henk gegeven. Hij is nog niet terug.",
  bron="RTV Oost, 19 december 2026", url="https://www.oost.nl/nieuws/3732782/henk-haalt-de-kerst-niet-kersthert-gestolen-uit-voortuin-in-albergen")
z(nr="004-C", techniek="Eén is anders", plaats="Blaatcott", kop="Schaap voortvluchtig", vraag="Welk schaap loopt de andere kant op?",
  ballon="Roekoe. Eentje wil ontsnappen.", ballon2="Roekoe. Die wilde naar het bos.", vraag2="Dit schaap loopt de andere kant op.",
  maak=lambda o: kudde(SEED_C, opl=o), held="1f411",
  echt_plaats="Wolcott (VS)", nieuws="Een schaap is al sinds 10 november op de vlucht in de bossen rond Wolcott. De politie zegt: nog steeds niet gevonden.",
  bron="Boston Globe, 18 december 2026", url="https://www.bostonglobe.com/2026/12/18/metro/runaway-emu-sheep-goats/")
z(nr="004-D", techniek="Wie was het?", plaats="Groenhampton", kop="Kerstsfeer gestolen", vraag="Wie pikte de kerstcadeaus?",
  ballon="Roekoe. Streep weg wie niet past.",
  maak=lambda o: d.wie(SEED_D, opl=o, dader_kop="1f438", zwaar=True), held="1f381",
  echt_plaats="Hampton (VS)", nieuws="Op de kerstoptocht 'arresteerde' de politie een groen figuur, voor diefstal van cadeaus en kerstsfeer. Een grap van de agenten zelf.",
  bron="Boston.com, 17 december 2026", url="https://www.boston.com/off-beat/live/the-off-beat-blog-quirky-new-england-stories-121526/")
z(nr="004-E", techniek="Welk stukje past?", plaats="Bronzassen", kop="Kunstwerk half weg", vraag="Welk stukje past in het gat?",
  ballon="Roekoe. Eén past precies.", ballon2="Roekoe. Het park is weer heel.", vraag2="Dit stukje sluit overal aan.",
  maak=lambda o: t.stukje(SEED_E, decor=PARK, achter="#DDE8CF", opl=o), held="1f300",
  echt_plaats="Assen (Drenthe)", nieuws="Van een bronzen kunstwerk op een landgoed is het bovenste deel verdwenen. Het onderste deel staat er nog. Waarschijnlijk losgezaagd.",
  bron="Drents Nieuws, 10 december 2026", url="https://www.drentsnieuws.nl/112/18360-deel-van-bronzen-kunstwerk-verdwenen-op-landgoed-valkenstijn")
PARK = ["1f333", "1f332", "1f344", "1f342", "1f341", "1f330", "1f43f", "1f426", "1f994", "1f300", "1f415", "1f407"]
SEED_B, SEED_C, SEED_D, SEED_E = 4, 9, 31, 12


def pagina_eon(zz):
    rijen = "".join(f'<div class="rijn" style="margin-top:22px"><div class="held" style="width:190px;height:190px">{d.emo(c, 95, 95, 170, rot=-6)}</div>'
                    f'<p class="nieuws" style="font-size:44px">{d.e(tekst)}<br><span class="bron" style="font-size:30px">Bron: {d.e(b)}</span></p></div>' for c, tekst, b, _ in zz["echt"])
    return f"""<div class="pag">{d.kopregels(zz, "echt gebeurd")}
<div class="echt3"><div><p class="groot">Echt gebeurd.</p>
<p class="plaatsje">Deze twee waren <b>echt</b>. De uil heb ik verzonnen.</p>{rijen}</div>
<div>{d.volgblok()}</div></div></div>"""


orig = d.paginas_van
def paginas(zz, w):
    p, info = orig(zz, w)
    if zz.get("soort") == "eon":
        p = [x for x in p if not x[0].startswith("3-")] + [("3-echt", pagina_eon(zz))]
    return p, info
d.paginas_van = paginas

if __name__ == "__main__":
    tmp = HIER / "_render"
    for r in asyncio.run(d.render(str(tmp), L, None)): print(r)
    for zz in L:
        letter = zz["nr"][-1].lower(); doel = HIER / letter
        shutil.rmtree(doel, ignore_errors=True); doel.mkdir()
        for f in sorted(tmp.glob(f"{zz['nr']}-*.jpg")):
            f.rename(doel / f.name.replace(zz["nr"] + "-", ""))
        info = {k: zz[k] for k in ("techniek", "plaats", "kop", "vraag", "echt_plaats", "nieuws", "bron", "url")}
        if zz.get("echt"): info["nieuws"] = " / ".join(x[1] for x in zz["echt"])
        _, extra = zz["maak"](False)
        info["controle"] = {k: (list(v) if isinstance(v, tuple) else v) for k, v in extra.items() if k not in ("indeling", "doel")}
        json.dump(info, open(doel / "info.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    shutil.rmtree(tmp)
