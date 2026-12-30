#!/usr/bin/env python3
"""De uitlegpost "Zo werkt het": drie dia's van 1080x1350 in de stijl van de krant, om bovenaan het profiel vast te zetten.
Dia 1 zegt wat dit account is, dia 2 hoe je meespeelt (ochtendpuzzel, antwoord in de reacties, 's avonds de Reel),
dia 3 wat echt is en wat verzonnen. Het is geen editie: geen nummer, geen oplossing eronder. Zie SKILL.md, Uitlegpost.

  python3 .claude/skills/dagkrant/scripts/uitleg.py uitleg/          maakt de drie dia's opnieuw en keurt de map
  python3 .claude/skills/dagkrant/scripts/uitleg.py uitleg/ --keur   keurt alleen (dia's, caption.txt, alt.json)

De post noemt 07:30 en de Reel van 's avonds. Verandert een van die twee, pas de tekst hier aan en maak hem opnieuw.
"""
import asyncio, json, pathlib, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import duif2 as d  # noqa: E402

INK, PAPIER, ROOD, WIT, NACHT = d.INK, d.PAPIER, d.ROOD, d.WIT, d.NACHT
GEEL = "#F4C430"
OCHTEND = "#FADF85"
DIAS = ["1-zo-werkt-het", "2-meespelen", "3-echt-en-verzonnen"]

CSS = d.CSS + f"""
.pag.nacht{{background:{NACHT};color:{WIT}}}
.nacht .strip .st{{border-color:{GEEL};color:{GEEL}}}
.nacht .strip{{justify-content:flex-start;gap:26px;padding:0 24px}}
.nacht .voet{{padding:0 22px}}
.ukop{{margin:26px 0 18px;font-family:Abril;font-weight:400;font-size:176px;line-height:.94;text-align:center;white-space:nowrap}}
.ukop em{{font-style:normal;color:{GEEL}}}
.upil{{display:flex;justify-content:center;margin:0 0 26px}}
.upil span{{display:inline-flex;align-items:center;height:64px;background:{ROOD};color:{WIT};font-family:Plex;font-weight:600;font-size:36px;letter-spacing:.04em;text-transform:uppercase;padding:0 26px;border-radius:12px;white-space:nowrap}}
.rijvak{{border:6px solid {INK};background:#E3D2AE;flex:none;box-shadow:0 0 0 5px {WIT}}}
.rijvak .vraag{{font-size:42px}}
.rij5{{display:flex;justify-content:center;gap:14px;padding:20px 0 52px}}
.rij5 .kaart{{width:180px;height:276px;overflow:visible}}
.rij5 .kaart .strepen{{inset:0}}
.rij5 .letter{{left:50%;margin-left:-31px;top:auto;bottom:-34px}}
.rij5 .kaart.goed{{border-width:9px}}
.nacht .voet{{margin-top:18px;align-items:center}}
.nacht .voet .duif{{width:292px;margin-left:-6px}}
.nacht .ballon{{color:{INK};font-size:67px;max-width:520px;padding:26px 34px 30px;text-wrap:balance}}
.nacht .veeg{{color:{WIT};font-size:36px;flex-direction:column;gap:16px;text-align:center;line-height:1.1}}
.nacht .veeg b{{width:116px;height:116px;font-size:68px}}
.stappen{{display:flex;flex-direction:column;gap:22px;flex:none}}
.stap{{position:relative;display:flex;align-items:center;gap:26px;height:236px;background:{WIT};border:5px solid {INK};box-shadow:10px 10px 0 rgba(0,0,0,.22);padding:0 28px 0 24px}}
.stap .nr{{flex:none;width:92px;height:92px;border-radius:50%;background:{INK};color:{WIT};display:flex;align-items:center;justify-content:center;font-family:Abril;font-size:62px;line-height:1}}
.stap .pic{{position:relative;flex:none;width:170px;height:170px}}
.stap .pic svg{{display:block;width:100%;height:100%}}
.stap h2{{margin:0 0 8px;font-family:Abril;font-weight:400;font-size:66px;line-height:1;white-space:nowrap}}
.stap h2 em{{font-style:normal;color:{ROOD}}}
.stap p{{margin:0;font-size:42px;line-height:1.14;font-weight:500;text-wrap:balance}}
.feiten span{{text-wrap:balance}}
.stap.ochtend{{background:{OCHTEND}}}
.stap.avond{{background:{NACHT};color:{WIT}}}.stap.avond .nr{{background:{GEEL};color:{INK}}}.stap.avond h2 em{{color:{GEEL}}}
.stap .pic svg.speel{{position:absolute;right:-8px;bottom:-8px;width:74px;height:74px}}
.uvoet{{flex:1;display:flex;align-items:center;gap:10px;min-height:0;margin-top:14px}}
.uvoet .duif{{width:200px;flex:none;margin-left:-8px}}.uvoet .duif svg{{display:block;width:100%}}
.uvoet .ballon{{font-size:46px;max-width:470px}}
.groot2{{font-family:Abril;font-size:118px;line-height:.98;margin:18px 0 0;white-space:nowrap}}
.groot2 em{{font-style:normal;color:{ROOD}}}
.feiten{{margin:40px 0 0;padding:0;list-style:none;display:flex;flex-direction:column;gap:40px}}
.feiten li{{display:flex;align-items:center;gap:24px;font-size:46px;line-height:1.12;font-weight:500}}
.feiten b{{flex:none;width:250px;text-align:center;font-family:Plex;font-weight:600;font-size:34px;letter-spacing:.06em;text-transform:uppercase;border:5px solid {ROOD};color:{ROOD};border-radius:10px;padding:6px 0 4px;transform:rotate(-2deg);background:{WIT}}}
.feiten b.groen{{border-color:#2E8B57;color:#2E8B57}}
.feiten s{{color:#777}}.feiten strong{{color:{ROOD};font-weight:800}}
.vb{{margin:34px 0 0}}.vb .knipsel{{width:100%;height:206px;padding-left:250px}}.vb .knipsel .e{{left:128px!important;top:100px!important}}.vb .knipsel p{{font-size:58px}}
.vb .bron{{margin:22px 0 0}}
"""

SPEEL = f"""<svg class="speel" viewBox="0 0 84 84"><circle cx="42" cy="42" r="36" fill="{ROOD}" stroke="{INK}" stroke-width="6"/>
<path d="M33 25 L61 42 L33 59 Z" fill="{WIT}" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/></svg>"""


def strip(links, stempel):
    return f'<div class="strip"><span>{links}</span><span class="st">{stempel}</span></div>'


def dia1():
    koppen = [("1f98a", "A"), ("1f436", "B"), ("1f99d", "C"), ("1f431", "D"), ("1f43b", "E")]
    kaarten = ""
    for i, (kop, letter) in enumerate(koppen):
        goed = i == 2
        kaarten += (f'<div class="kaart{" goed" if goed else ""}"><div class="strepen"></div>'
                    f'{d.emo(kop, 90 - (4 if goed else 0), 146 - (4 if goed else 0), 158)}'
                    + (d.emo("1f3a9", 84, 56, 92, rot=-9) if goed else "")
                    + f'<span class="letter">{letter}</span></div>')
    return f"""<div class="pag nacht">{strip("Detective Duif · zo werkt het", "start hier")}
<h1 class="ukop">Elke dag<br><em>één zaak.</em></h1>
<div class="upil"><span>Een pittige puzzel bij echt nieuws</span></div>
<div class="rijvak"><div class="vraag rood">Wie was het? Jij lost het op.</div><div class="rij5">{kaarten}</div></div>
<div class="voet"><div class="duif">{d.duif_svg("verdacht")}</div><div class="ballon">Roekoe. Veeg, ik leg het uit.</div><div class="veeg"><b>→</b>in 3<br>stappen</div></div></div>"""


def dia2():
    vergroot = f'<div style="position:relative;width:170px;height:170px">{d.emo("1f50d", 85, 85, 150)}</div>'
    haan = f'<div style="position:relative;width:170px;height:170px">{d.emo("1f413", 85, 85, 160)}</div>'
    uil = f'<div style="position:relative;width:170px;height:170px">{d.emo("1f989", 78, 82, 156)}{SPEEL}</div>'
    stappen = [("1", haan, "<em>07:30</em> de puzzel", "Elke ochtend een nieuwe zaak.<br>Elke dag een andere soort.", "ochtend"),
               ("2", vergroot, "Los <em>’m</em> op", "Zet je antwoord in de reacties.<br>Veeg daarna voor de oplossing.", ""),
               ("3", uil, "<em>’s Avonds</em> de Reel", "Nog een puzzel, nu tegen de klok.<br>Haal jij het op tijd?", "avond")]
    blok = "".join(f'<div class="stap {cls}"><span class="nr">{n}</span><div class="pic">{pic}</div><div><h2>{kop}</h2><p>{tekst}</p></div></div>'
                   for n, pic, kop, tekst, cls in stappen)
    return f"""<div class="pag">{strip("Detective Duif · zo werkt het", "3 stappen")}
<div class="mast">De Krant van<b>Detective Duif</b></div>
<h1 class="kop">Zo speel je mee.</h1>
<div class="stappen">{blok}</div>
<div class="uvoet"><div class="duif">{d.duif_svg("blij")}</div><div class="ballon">Roekoe. Eerst zelf proberen.</div><div class="veeg">echt gebeurd?<b>→</b></div></div></div>"""


def dia3():
    return f"""<div class="pag">{strip("Detective Duif · zo werkt het", "eerlijk gezegd")}
<div class="mast">De Krant van<b>Detective Duif</b></div>
<div class="echt3"><div><p class="groot2">Echt nieuws.<br><em>Verzonnen dader.</em></p>
<div class="vb"><div class="knipsel echtvb">{d.emo("1f410", 128, 100, 170)}<p>Twee geiten ontsnappen. En daarna nog een keer.</p><em style="color:#2E8B57">echt gebeurd</em></div>
<p class="bron">Bron: Omroep Brabant, 21 december 2026</p></div>
<ul class="feiten">
<li><b>woordgrap</b><span>In de krant heet Zevenbergen dan <strong>Zevengeiten</strong>.</span></li>
<li><b>verzonnen</b><span>De dader en alle personages.</span></li>
<li><b>AI</b><span>Gemaakt met AI, en dat zeggen we.</span></li>
</ul></div>
<div>{d.volgblok()}</div></div></div>"""


async def render(uit):
    from playwright.async_api import async_playwright
    uit = pathlib.Path(uit).resolve(); uit.mkdir(parents=True, exist_ok=True)
    async with async_playwright() as p:
        br = await p.chromium.launch(**({"executable_path": "/opt/pw-browsers/chromium"} if pathlib.Path("/opt/pw-browsers/chromium").exists() else {}))
        pg = await br.new_page(viewport={"width": 1080, "height": 1350})
        for naam, body in zip(DIAS, (dia1(), dia2(), dia3())):
            f = uit / f"_{naam}.html"
            f.write_text(f"<!doctype html><meta charset='utf-8'><style>{CSS}</style>{body}", encoding="utf-8")
            await pg.goto(f"file://{f}"); await pg.wait_for_timeout(300)
            over = await pg.evaluate("""() => { const p = document.querySelector('.pag');
              const breed = [...document.querySelectorAll('.kop,.mast,.vraag,.strip,.groot2,.ukop,.stap h2,.upil span')].filter(x => x.scrollWidth > x.clientWidth + 1).map(x => x.className);
              const klein = [...document.querySelectorAll('.pag *')].filter(x => x.children.length === 0 && !x.closest('svg') && x.textContent.trim() && parseFloat(getComputedStyle(x).fontSize) < 30).map(x => x.textContent.trim().slice(0, 14));
              const buiten = [...document.querySelectorAll('.pag *')].filter(x => { const r = x.getBoundingClientRect(); return r.width && (r.right > 1081 || r.bottom > 1351 || r.left < -1); }).map(x => x.className || x.tagName).slice(0, 6);
              return [p.scrollHeight, p.scrollWidth, breed, klein, buiten] }""")
            await pg.screenshot(path=str(uit / f"{naam}.jpg"), type="jpeg", quality=90)
            print(naam, "OK" if (over[0] <= 1352 and over[1] <= 1082 and not over[2] and not over[3] and not over[4]) else f"PAST NIET {over}")
            f.unlink()
        await br.close()


def keur(uit):
    """Controleert wat er online gaat: drie dia's op maat, een bijschrift zonder @ met vijf hashtags, en per dia een beschrijving."""
    from PIL import Image
    uit = pathlib.Path(uit); fout = []
    for naam in DIAS:
        p = uit / f"{naam}.jpg"
        if not p.is_file(): fout.append(f"{p.name} ontbreekt")
        elif Image.open(p).size != (1080, 1350): fout.append(f"{p.name} is niet 1080 bij 1350")
    try:
        tekst = (uit / "caption.txt").read_text(encoding="utf-8").strip()
        if not 0 < len(tekst) <= 2200: fout.append("caption.txt is leeg of langer dan 2200 tekens")
        if "@" in tekst: fout.append("caption.txt noemt een account met @")
        if len([w for w in tekst.split("\n")[-1].split() if w.startswith("#")]) != 5: fout.append("de laatste regel van caption.txt heeft geen vijf hashtags")
        if "Gemaakt met AI" not in tekst: fout.append("caption.txt zegt niet dat het met AI is gemaakt")
    except OSError: fout.append("caption.txt ontbreekt")
    try:
        alt = json.loads((uit / "alt.json").read_text(encoding="utf-8"))
        for naam in DIAS:
            t = alt.get(f"{naam}.jpg") if isinstance(alt, dict) else None
            if not isinstance(t, str) or not 0 < len(t) <= 1000 or "@" in t: fout.append(f"alt.json: de tekst bij {naam}.jpg ontbreekt, is te lang of noemt een account met @")
    except (OSError, ValueError): fout.append("alt.json ontbreekt of is geen geldige JSON")
    print("OK: de uitlegpost is compleet" if not fout else "NIET GOED: " + " | ".join(fout))
    return not fout


if __name__ == "__main__":
    doel = next((x for x in sys.argv[1:] if not x.startswith("--")), "uitleg")
    if "--keur" not in sys.argv: asyncio.run(render(doel))
    sys.exit(0 if keur(doel) else 1)
