#!/usr/bin/env python3
"""Dader van de Dag: zet een editie (JSON) om in drie JPEG's van 1080x1350.

Gebruik:  python3 render.py editie.json uitmap/
Stopt met exitcode 1 als de puzzel niet precies één oplossing heeft
of als verplichte velden ontbreken.
"""
import asyncio, html, itertools, json, pathlib, sys

HIER = pathlib.Path(__file__).resolve().parent.parent
FONTS = HIER / "assets" / "fonts"
DUIF = (HIER / "assets" / "duif.svg").read_text(encoding="utf-8")
OGEN = {
    "normaal": None,
    "verdacht": '<g class="oog"><circle cx="150" cy="82" r="9" fill="#E8862A" stroke="#1A1A1A" stroke-width="3"/><circle cx="152" cy="84" r="4" fill="#1A1A1A"/><path d="M140 82 a10 10 0 0 1 20 0 z" fill="#9AA1AB" stroke="#1A1A1A" stroke-width="3"/></g>',
    "blij": '<g class="oog"><path d="M142 85 q8 -9 16 0" fill="none" stroke="#1A1A1A" stroke-width="5" stroke-linecap="round"/></g>',
}


def duif_svg(stemming="normaal"):
    vervang = OGEN.get(stemming)
    if not vervang:
        return DUIF
    import re as _re
    return _re.sub(r'<g class="oog">.*?</g>', vervang, DUIF, count=1, flags=_re.S)
ROOD = "#C8102E"

VERPLICHT = ["editie", "datum", "plaats", "kicker", "kop", "intro", "plekken",
             "verdachten", "aanwijzingen", "regel", "logica", "oplossing", "bron"]


def e(t):
    return html.escape(str(t))


# ---------- puzzelcheck ----------
def los_op(d):
    """Brute force: elke verdachte op een andere plek. Geeft alle oplossingen terug."""
    namen = [v["naam"] for v in d["verdachten"]]
    plekken = d["plekken"]
    feiten = d["logica"]["feiten"]
    dader_plek = d["logica"]["dader_plek"]
    goed = []
    for perm in itertools.permutations(plekken, len(namen)):
        toewijzing = dict(zip(namen, perm))
        ok = True
        for f in feiten:
            soort, wie, waar = f
            if soort == "is" and toewijzing[wie] != waar: ok = False
            if soort == "niet" and toewijzing[wie] == waar: ok = False
        if ok:
            dader = [n for n, p in toewijzing.items() if p == dader_plek]
            goed.append((toewijzing, dader[0] if dader else None))
    return goed


def check(d):
    fouten = [k for k in VERPLICHT if k not in d]
    if fouten:
        return "Ontbrekende velden: " + ", ".join(fouten)
    if len(d["verdachten"]) != 3 or len(d["plekken"]) != 3:
        return "Precies 3 verdachten en 3 plekken nodig."
    if not 3 <= len(d["aanwijzingen"]) <= 5:
        return "3 tot 5 aanwijzingen nodig."
    opl = los_op(d)
    if len(opl) != 1:
        return f"Puzzel heeft {len(opl)} oplossingen in plaats van 1."
    toewijzing, dader = opl[0]
    if dader != d["oplossing"]["dader"]:
        return f"Logica geeft dader {dader}, maar oplossing zegt {d['oplossing']['dader']}."
    return None


# ---------- onderdelen ----------
def kop_html(d, pagina):
    return f"""<header class="mast">
<div class="mastrij"><span><b>Dader van de Dag</b></span><span>Editie {int(d['editie']):03d} · {e(d['datum'])}</span></div>
<p class="dekrant">De Krant van</p><h1 class="plaats">{e(d['plaats'])}</h1></header>""" if pagina == "cover" else f"""<header class="kopje">
<p class="kleinmast">De Krant van {e(d['plaats'])}</p><span class="mono">Editie {int(d['editie']):03d} · {pagina}</span></header>"""


GEZICHT = {
    "pet": '<path d="M24 46 q26 -28 52 0 z" fill="#1A1A1A"/><rect x="60" y="41" width="26" height="6" rx="3" fill="#1A1A1A"/>',
    "knot": '<circle cx="50" cy="24" r="11" fill="#1A1A1A"/><circle cx="40" cy="58" r="7" fill="none" stroke="#1A1A1A" stroke-width="3"/><circle cx="60" cy="58" r="7" fill="none" stroke="#1A1A1A" stroke-width="3"/>',
    "muts": '<path d="M25 50 q25 -40 50 0 z" fill="#1A1A1A"/><circle cx="50" cy="15" r="6" fill="#1A1A1A"/>',
    "bakker": '<path d="M27 40 q-8 -22 12 -20 q11 -15 22 0 q20 -2 12 20 z" fill="#FFF" stroke="#1A1A1A" stroke-width="4"/>',
    "kaal": '<path d="M30 44 q20 -16 40 0" fill="none" stroke="#1A1A1A" stroke-width="4"/>',
    "krullen": '<g fill="#1A1A1A"><circle cx="32" cy="40" r="9"/><circle cx="46" cy="32" r="10"/><circle cx="62" cy="34" r="9"/><circle cx="70" cy="44" r="8"/></g>',
}


def portret(v):
    extra = GEZICHT.get(v.get("uiterlijk", "kaal"), GEZICHT["kaal"])
    ogen = "" if v.get("uiterlijk") == "knot" else '<circle cx="41" cy="60" r="3" fill="#1A1A1A"/><circle cx="59" cy="60" r="3" fill="#1A1A1A"/>'
    return f'''<svg viewBox="0 0 100 100" width="88" height="88" aria-hidden="true"><circle cx="50" cy="60" r="26" fill="#F7F4EE" stroke="#1A1A1A" stroke-width="4"/>{extra}{ogen}<path d="M41 72 q9 6 18 0" fill="none" stroke="#1A1A1A" stroke-width="4" stroke-linecap="round"/></svg>'''


def kaart(plekken, markeer=None):
    pos = [(90, 300), (220, 160), (350, 292)]
    huizen, labels = [], []
    for (x, y), naam in zip(pos, plekken):
        kleur = ROOD if naam == markeer else "#1A1A1A"
        huizen.append(f'<g transform="translate({x} {y})" stroke="{kleur}" stroke-width="4" stroke-linejoin="round"><path d="M-40 0 V-44 L0 -74 L40 -44 V0 Z" fill="#F7F4EE"/><rect x="-11" y="-28" width="22" height="28" fill="{kleur}"/></g>')
        labels.append(f'<text x="{x}" y="{y + 36}" fill="{kleur}">{e(naam)}</text>')
    return f'''<svg viewBox="0 0 440 400" style="position:absolute;inset:0;width:100%;height:100%"><path d="M90 300 C150 260 200 230 220 160 M220 160 C250 210 300 260 350 292" fill="none" stroke="#1A1A1A" stroke-width="4" stroke-dasharray="10 10" stroke-linecap="round"/>{"".join(huizen)}<g font-family="Plex" font-size="21" font-weight="600" text-anchor="middle">{"".join(labels)}</g></svg>'''


CSS = f"""
@font-face{{font-family:Abril;src:url('file://{FONTS}/AbrilFatface-Regular.ttf')}}
@font-face{{font-family:Plex;src:url('file://{FONTS}/IBMPlexMono-Regular.ttf');font-weight:400}}
@font-face{{font-family:Plex;src:url('file://{FONTS}/IBMPlexMono-SemiBold.ttf');font-weight:600 700}}
@font-face{{font-family:Serif4;src:url('file://{FONTS}/SourceSerif4-VF.ttf');font-weight:200 900}}
@font-face{{font-family:Serif4;src:url('file://{FONTS}/SourceSerif4-Italic-VF.ttf');font-style:italic;font-weight:200 900}}
*{{box-sizing:border-box}}body{{margin:0}}
.pag{{width:1080px;height:1350px;padding:56px 64px;background:#EFEBE3;color:#1A1A1A;font-family:Serif4,Georgia,serif;display:flex;flex-direction:column;gap:26px;overflow:hidden}}
.mono{{font-family:Plex,monospace;font-size:20px;letter-spacing:.08em;text-transform:uppercase}}
.mast{{display:flex;flex-direction:column;align-items:center;gap:6px;border-top:8px solid #1A1A1A;border-bottom:4px double #1A1A1A;padding:14px 0 18px}}
.mastrij{{align-self:stretch;display:flex;justify-content:space-between;font-family:Plex;font-size:20px;letter-spacing:.08em;text-transform:uppercase}}
.dekrant{{margin:6px 0 0;font-style:italic;font-size:44px;line-height:1.1}}
.plaats{{margin:0;font-family:Abril;font-weight:400;font-size:124px;line-height:1;white-space:nowrap}}
.kicker{{margin:0;font-family:Plex;font-size:22px;font-weight:600;letter-spacing:.1em;text-transform:uppercase;color:{ROOD}}}
.kop{{margin:0;font-family:Abril;font-weight:400;font-size:92px;line-height:.98}}
.intro{{margin:0;font-size:32px;line-height:1.3}}
.kopje{{display:flex;justify-content:space-between;align-items:flex-end;gap:24px;border-bottom:4px double #1A1A1A;padding-bottom:14px}}
.kleinmast{{margin:0;font-family:Abril;font-size:40px;line-height:1}}
h2{{margin:0;font-family:Abril;font-weight:400;font-size:62px;line-height:1.05}}
.label{{margin:0;font-family:Plex;font-size:20px;font-weight:600;letter-spacing:.08em;text-transform:uppercase}}
.rij{{display:grid;grid-template-columns:1fr 1fr;gap:32px}}
.kaart{{border:3px solid #1A1A1A;background:#E4DED2;aspect-ratio:11/10;position:relative}}
.verd{{display:flex;gap:16px;align-items:center;border-top:2px solid #1A1A1A;padding-top:12px}}
.verd b{{font-size:27px}} .verd p{{margin:4px 0 0;font-size:19px;line-height:1.35}}
ol{{margin:0;padding:0;list-style:none;display:flex;flex-direction:column;gap:12px;font-size:27px;line-height:1.3}}
ol li{{display:flex;gap:18px;align-items:baseline}} ol li span:first-child{{flex:none;font-family:Plex;font-weight:600;color:{ROOD}}}
.regel{{margin:0;font-size:22px;font-style:italic;color:#4A4640}}
.voet{{margin-top:auto;display:flex;justify-content:space-between;align-items:center;gap:24px;background:#1A1A1A;color:#EFEBE3;padding:24px 28px}}
.voet p{{margin:0}} .groot{{font-size:34px;font-weight:800}}
.duifvak{{flex:1;min-height:0;display:flex;align-items:flex-end;gap:24px;border:3px solid #1A1A1A;background:#E4DED2;padding:24px 28px 0;position:relative}}
.duifvak img{{height:100%;max-height:520px}}
.ballon{{align-self:center;background:#FFF;border:3px solid #1A1A1A;border-radius:28px 28px 28px 4px;padding:22px 26px;font-size:30px;line-height:1.3;max-width:520px}}
.ballon b{{font-family:Plex;font-size:18px;letter-spacing:.08em;text-transform:uppercase;color:{ROOD};display:block;margin-bottom:6px}}
.knop{{margin:0;padding:12px 20px;background:{ROOD};color:#FFF;font-family:Plex;font-size:20px;font-weight:600;letter-spacing:.06em;text-transform:uppercase}}
.stap{{font-size:28px;line-height:1.35;margin:0}}
"""


def pagina(body):
    return f"<!doctype html><html lang=nl><head><meta charset=utf-8><style>{CSS}</style></head><body><div class=pag>{body}</div></body></html>"


def duif_img(map_, stemming="normaal"):
    p = map_ / f"_duif-{stemming}.svg"
    p.write_text(duif_svg(stemming), encoding="utf-8")
    return f'<img src="file://{p}" alt="">'


def cover(d, uit):
    quote = d.get("duif_zegt", "Roekoe. Drie verdachten, één dader. Kijk jij mee?")
    return pagina(f"""{kop_html(d, 'cover')}
<section style="display:flex;flex-direction:column;gap:14px"><p class="kicker">{e(d['kicker'])}</p><h2 class="kop">{e(d['kop'])}</h2><p class="intro">{e(d['intro'])}</p></section>
<div class="duifvak">{duif_img(uit, d.get('duif_stemming', 'verdacht'))}<p class="ballon"><b>Detective Duif</b>{e(quote)}</p></div>
<div style="display:flex;justify-content:space-between;align-items:center;gap:24px"><p style="margin:0;font-size:30px;font-weight:800">Swipe voor het dossier →</p><p class="knop">Oplossing morgen 07:30</p></div>
<p class="mono" style="margin:-10px 0 0;font-size:16px;color:#4A4640;display:flex;justify-content:space-between"><span>Fictie, losjes naar echt nieuws · gemaakt met AI</span><span>@detectiveduif</span></p>""")


def puzzel(d):
    verd = "".join(f'<div class="verd">{portret(v)}<div><b>{e(v["naam"])}</b><p>{e(v["notitie"])}</p></div></div>' for v in d["verdachten"])
    clues = "".join(f"<li><span>{i:02d}</span><span>{e(t)}</span></li>" for i, t in enumerate(d["aanwijzingen"], 1))
    return pagina(f"""{kop_html(d, 'p. 2')}
<h2>Het dossier: {e(d.get('dossiertitel', d['kop'].lower()))}</h2>
<div class="rij"><figure style="margin:0;display:flex;flex-direction:column;gap:10px"><p class="label">Plattegrond {e(d['plaats'])}</p><div class="kaart">{kaart(d['plekken'])}</div></figure>
<section style="display:flex;flex-direction:column;gap:12px"><p class="label">De verdachten</p>{verd}</section></div>
<section style="display:flex;flex-direction:column;gap:12px"><p class="label" style="border-top:2px solid #1A1A1A;padding-top:14px">De aanwijzingen</p><ol>{clues}</ol><p class="regel">{e(d['regel'])}</p></section>
<footer class="voet"><p class="groot">Wie was 't — en waar?</p><p class="mono" style="font-size:18px;text-align:right">Bonus: welke echte plaats?<br>Oplossing morgen 07:30</p></footer>""")


def oplossing(d, uit):
    o, b = d["oplossing"], d["bron"]
    stappen = "".join(f'<p class="stap">{i}. {e(s)}</p>' for i, s in enumerate(o["uitleg"], 1))
    return pagina(f"""{kop_html(d, 'oplossing')}
<p class="kicker">Zaak gesloten</p><h2 class="kop" style="font-size:84px">{e(o['dader'])} was 't — {e(o.get('plek_zin', 'bij ' + o['plek'].lower()))}.</h2>
<section style="display:flex;flex-direction:column;gap:12px">{stappen}</section>
<div class="duifvak" style="max-height:420px">{duif_img(uit, 'blij')}<p class="ballon"><b>Detective Duif</b>{e(o.get('duif_zegt', 'Roekoe. Zaak gesloten.'))}</p></div>
<footer class="voet" style="flex-direction:column;align-items:flex-start;gap:8px"><p class="mono" style="font-size:18px">Bonusantwoord</p><p class="groot">{e(d['plaats'])} = {e(b['echte_plaats'])}</p><p style="font-size:20px">Naar: {e(b['medium'])}, {e(b['datum'])}. Personages en dader zijn verzonnen.</p></footer>""")


async def schiet(pagina_html, pad):
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        kw = {"args": ["--no-sandbox"]}
        for c in ("/usr/bin/google-chrome", "/opt/pw-browsers/chromium"):
            if pathlib.Path(c).exists():
                kw["executable_path"] = c; break
        br = await p.chromium.launch(**kw)
        pg = await br.new_page(viewport={"width": 1080, "height": 1350})
        tmp = pad.with_suffix(".html")
        tmp.write_text(pagina_html, encoding="utf-8")
        await pg.goto(f"file://{tmp}")
        await pg.evaluate("document.fonts.ready")
        await pg.wait_for_timeout(250)
        te_lang = await pg.evaluate("document.querySelector('.pag').scrollHeight > 1352")
        await pg.screenshot(path=str(pad), type="jpeg", quality=90)
        await br.close()
        tmp.unlink()
        return te_lang


def main():
    if len(sys.argv) != 3:
        sys.exit("Gebruik: render.py editie.json uitmap/")
    d = json.loads(pathlib.Path(sys.argv[1]).read_text(encoding="utf-8"))
    fout = check(d)
    if fout:
        print("AFGEKEURD:", fout); sys.exit(1)
    uit = pathlib.Path(sys.argv[2]).resolve(); uit.mkdir(parents=True, exist_ok=True)
    werk = {"01-cover.jpg": cover(d, uit), "02-puzzel.jpg": puzzel(d), "03-oplossing.jpg": oplossing(d, uit)}
    problemen = []
    for naam, h in werk.items():
        if asyncio.run(schiet(h, uit / naam)):
            problemen.append(naam)
    for f in uit.glob("_duif-*.svg"):
        f.unlink()
    if problemen:
        print("TE VEEL TEKST op:", ", ".join(problemen), "- kort de tekst in en render opnieuw."); sys.exit(1)
    print("OK:", ", ".join(werk))


if __name__ == "__main__":
    main()
