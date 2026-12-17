import asyncio, json, pathlib, sys
import duif2 as d
REPO = pathlib.Path(__file__).resolve().parent.parent
for regel in open(pathlib.Path(__file__).resolve().parent / "_maten.txt"):
    c, sx, sy, kx, ky = regel.replace("(", "").replace(")", "").replace(",", "").split()
    d.FIGUUR[c] = dict(kruin=(float(kx), float(ky)), staart=(float(sx) - .03, float(sy)))
I = {101: ("1f476", "het kindje", "HERDER"), 102: ("1f5ff", "het beeld", "BEELDEN"), 103: ("1f6f4", "de step", "ARDENNEN"), 104: ("1f998", "de wallaby", "HUPPEL"),
     105: ("1f40e", "het paard", "RINGWEG"), 106: ("1f40d", "de slang", "MOTORKAP"), 107: ("1f964", "de beker", "KERSTMARKT"), 108: ("1f36a", "de koek", "PEPERKOEK"),
     109: ("1f5bc", "het kunstwerk", "KUNSTWERK"), 110: ("1face", "de eland", "STANDBEELD"), 111: ("1f385", "de kerstman", "OPBLAAS"), 112: ("1f384", "de kerstboom", "LISBURN"),
     113: ("1f48c", "de kaart", "BUURMAN"), 114: ("1f98c", "het rendier", "VOORTUIN"), 115: ("1f68c", "de bus", "VERTREK"), 116: ("1f996", "de dino", "TANKSTATION"),
     117: ("1f43a", "de coyote", "DEURBEL"), 118: ("1f9a6", "de otter", "VLIEGVELD"), 119: ("1f410", "de geit", "POLITIE"), 120: ("1f95c", "de pinda", "PINDAKAAS"),
     121: ("1f998", "de kangoeroe", "JACK"), 122: ("1face", "de eland", "LAMPJES"), 123: ("1f986", "de eend", "BADEEND"), 124: ("1f45f", "de schoen", "MARATHON"),
     125: ("1f36c", "het zakje", "SUIKER"), 126: ("1f422", "de schildpad", "SCHILDPAD"), 127: ("1f36e", "de pudding", "OVEROMA"), 128: ("1f4f7", "de camera", "PIEPKLEIN"),
     129: ("1f43a", "de wolf", "HUISDIER"), 130: ("1f408", "de kat", "RETOUR")}
DIER = ["1f407", "1f43f", "1f415", "1f98c", "1f410", "1f402", "1facf", "1f408"]
ZW = dict(kr=(5, 7), ys=[d.SH - 178, 470, 330, 196], hoek=20)
def opties(nr):
    em, wat, woord = I[nr]
    e = json.load(open(REPO / f"testedities/{nr}/editie.json"))
    kop = e["kop"]; z0 = dict(nr=nr, plaats=e["plaats"], sterk=3)
    Wat = wat[0].upper() + wat[1:]
    uit = []
    def voeg(tech, veld, info, vraag, ballon):
        z = dict(z0, techniek=tech)
        uit.append((tech, d.pagina(z, kop, veld, vraag, ballon, "verdacht", "oplossing"), info))
    v, i = d.zoek(nr, doel=em, lijkt=tuple(x for x in DIER if x != em)[:6], zicht=(.25, .42)); voeg("Zoek 'm", v, i, f"Waar is {wat}?", "Roekoe. Ik zie 'm al.")
    v, i = d.draad(nr, spook=em, andere=("1f381", "26c4"), **ZW); voeg("Volg de draad", v, i, f"Welke draad gaat naar {wat}?", "Roekoe. Volg de draad.")
    v, i = d.schaduw(nr, doel=em, ander="1f995" if em != "1f995" else "1f998"); voeg("Schaduwspel", v, i, f"Welke schaduw is van {wat}?", "Roekoe. Kijk heel precies.")
    if nr % 2:
        v, i = d.wie(nr); voeg("Wie was het?", v, i, "Wie deed het?", "Roekoe. Streep weg wie niet past.")
    else:
        v, i = d.getuige(nr, "kijk", buit=em); voeg("Ooggetuige", v, i, "Kijk 5 tellen. Veeg dan.", "Roekoe. Onthoud alles.")
    afl = [c for c in "OKSBTL" if c not in woord]
    v, i = d.code(nr, woord=woord, afleiders="".join(afl)); voeg("Kraak de code", v, i, "Van wie komt de kaart?", "Roekoe. Gebruik de sleutel.")
    return uit
async def main(uitmap):
    from playwright.async_api import async_playwright
    uitp = pathlib.Path(uitmap); uitp.mkdir(parents=True, exist_ok=True); fout = []
    async with async_playwright() as p:
        br = await p.chromium.launch(executable_path="/opt/pw-browsers/chromium")
        pg = await br.new_page(viewport={"width": 1080, "height": 1350})
        for nr in sorted(I):
            for k, (tech, body, info) in enumerate(opties(nr), 1):
                if not info.get("uniek") or not info.get("elke_aanwijzing_nodig", True): fout.append((nr, tech, "ongeldig"))
                f = uitp / "_t.html"; f.write_text(f"<!doctype html><meta charset='utf-8'><style>{d.CSS}</style>{body}", encoding="utf-8")
                await pg.goto(f"file://{f}"); await pg.wait_for_timeout(120)
                over = await pg.evaluate("() => [...document.querySelectorAll('.kop,.vraag,.strip')].filter(x => x.scrollWidth > x.clientWidth + 1).map(x => x.className)")
                if over: fout.append((nr, tech, over))
                await pg.screenshot(path=str(uitp / f"{nr}-{k}.jpg"), type="jpeg", quality=80)
        await br.close()
    print("fouten:", fout)
asyncio.run(main(sys.argv[1]))
