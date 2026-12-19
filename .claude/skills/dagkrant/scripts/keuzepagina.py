#!/usr/bin/env python3
"""Maakt kandidaten/NNN/index.html: de keuzepagina met alle opties (a, b, c, d, e) en de oplossing van gisteren.

Gebruik: python3 keuzepagina.py kandidaten/NNN edities/VORIGE [aanbevolen-letter]
Per optie in kandidaten/NNN/<letter>/: info.json (techniek, plaats, kop, vraag, echt_plaats, nieuws, bron, url)
of een klassieke editie.json, alle dia's als *.jpg (op naam gesorteerd), caption.txt, oplossing-reactie.txt
en notitie.txt. Werk daarna het artifact bij met index.html en alle JPEG's op dezelfde relatieve paden.
"""
import html, json, os, shutil, sys

e = lambda s: html.escape(str(s), quote=True)


def lees(*p):
    f = os.path.join(*p)
    return open(f, encoding="utf-8").read().strip() if os.path.exists(f) else ""


def gegevens(map_, letter):
    p = os.path.join(map_, letter)
    if os.path.exists(os.path.join(p, "info.json")):
        return json.load(open(os.path.join(p, "info.json"), encoding="utf-8"))
    d = json.load(open(os.path.join(p, "editie.json"), encoding="utf-8"))
    b = d["bron"]
    return dict(techniek="Klassiek dossier", plaats=d["plaats"], kop=d["kop"], vraag="Wie was 't, en waar?",
                echt_plaats=b["echte_plaats"], nieuws=d["intro"], bron=f"{b['medium']}, {b['datum']}", url=b["url"])


def optie(map_, letter, aanbevolen):
    i = gegevens(map_, letter)
    jpgs = sorted(f for f in os.listdir(os.path.join(map_, letter)) if f.endswith(".jpg"))
    imgs = "".join(f'<img src="{letter}/{f}" alt="Optie {letter.upper()}, dia {n}" loading="lazy">' for n, f in enumerate(jpgs, 1))
    badge = '<span class="tip">Aanrader</span>' if letter == aanbevolen else ""
    notitie = lees(map_, letter, "notitie.txt")
    return f"""<section class="optie" id="optie-{letter}">
<header><span class="letter">{letter.upper()}</span><div><h2>{e(i['techniek'])} {badge}</h2>
<p class="kop">De Krant van {e(i['plaats'])} · {e(i['kop'])} · {len(jpgs)} dia's</p></div></header>
<p class="bron">Naar {e(i['bron'])} · echte plaats {e(i['echt_plaats'])} · <a href="{e(i['url'])}">bericht</a></p>
{f'<p class="notitie">{e(notitie)}</p>' if notitie else ''}
<div class="rij">{imgs}</div>
<h3>Caption</h3><pre>{e(lees(map_, letter, 'caption.txt'))}</pre>
<h3>Reactie met de oplossing</h3><pre>{e(lees(map_, letter, 'oplossing-reactie.txt'))}</pre>
</section>"""


def main():
    map_, vorige = sys.argv[1], sys.argv[2]
    aanbevolen = sys.argv[3].lower() if len(sys.argv) > 3 else ""
    letters = sorted(l for l in os.listdir(map_) if len(l) == 1 and os.path.isdir(os.path.join(map_, l)))
    klassiek = os.path.exists(os.path.join(vorige, "editie.json"))
    if klassiek:
        vd = json.load(open(os.path.join(vorige, "editie.json"), encoding="utf-8"))
        os.makedirs(os.path.join(map_, "vorige"), exist_ok=True)
        shutil.copy(os.path.join(vorige, "03-oplossing.jpg"), os.path.join(map_, "vorige", "03-oplossing.jpg"))
    else:  # 2.0-editie: de oplossing zit al in de carousel, alleen een reactietekst
        vi = json.load(open(os.path.join(vorige, "info.json"), encoding="utf-8"))
        vd = dict(editie=int(os.path.basename(os.path.normpath(vorige))), plaats=vi["plaats"])
    nr = os.path.basename(os.path.normpath(map_))
    datum = vd.get("datum_volgende") or ""
    nav = " · ".join(f'<a href="#optie-{l}">{l.upper()}</a>' for l in letters)
    page = f"""<!DOCTYPE html><html lang="nl"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Kies de editie van morgen</title>
<meta name="claude:search" content="Keuzepagina van de redactie: meerdere volledig uitgewerkte puzzelposts voor morgen naast elkaar, elk met een andere speurtechniek, met alle dia's, caption en reactietekst, plus de oplossing van de vorige post. Je kiest één optie. Krantenstijl in zwart, crème en rood.">
<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Abril+Fatface&family=Source+Serif+4:wght@400;600&display=swap" rel="stylesheet">
<style>
:root{{color-scheme:light dark;--bg:light-dark(#efebe3,#171513);--ink:light-dark(#1a1a1a,#f1ece2);--rood:light-dark(#c8102e,#ff5a6e);--lijn:light-dark(#1a1a1a,#d9d2c4);--vak:light-dark(#fff,#24211e)}}
:root[data-theme=light]{{color-scheme:light}}:root[data-theme=dark]{{color-scheme:dark}}
*{{box-sizing:border-box;min-width:0}}
body{{margin:0;background:var(--bg);color:var(--ink);font:17px/1.55 "Source Serif 4",Georgia,serif;overflow-x:clip}}
main{{max-width:1240px;margin:auto;padding:24px 16px 64px}}
h1,h2{{font-family:"Abril Fatface",Georgia,serif;font-weight:400;line-height:1.05;margin:0}}
h1{{font-size:clamp(32px,6vw,52px);border-bottom:3px double var(--lijn);padding-bottom:12px}}
h2{{font-size:28px}}h3{{font-size:16px;margin:18px 0 6px}}
a{{color:var(--rood)}}
.uitleg{{font-size:18px;max-width:70ch}}
nav{{display:flex;gap:16px;flex-wrap:wrap;margin:12px 0 24px;font-weight:600}}
.optie,.vorige{{border-top:3px solid var(--lijn);padding:20px 0 28px}}
.optie header{{display:flex;gap:16px;align-items:center}}
.letter{{flex:none;width:56px;height:56px;display:grid;place-items:center;background:var(--rood);color:#fff;font:400 34px "Abril Fatface",serif}}
.kop{{margin:2px 0 0}}.bron{{margin:10px 0 4px;font-size:15px}}.notitie{{margin:4px 0 12px;font-style:italic}}
.tip{{font:600 14px "Source Serif 4",serif;background:var(--ink);color:var(--bg);padding:3px 8px;vertical-align:middle}}
.rij{{display:flex;gap:12px;overflow-x:auto;scroll-snap-type:x mandatory;padding-bottom:8px}}
.rij img{{flex:none;width:min(420px,82vw);height:auto;scroll-snap-align:start;border:1px solid var(--lijn)}}
pre{{white-space:pre-wrap;background:var(--vak);padding:12px 14px;font:15px/1.5 ui-monospace,Menlo,monospace;overflow-x:auto;margin:0}}
</style></head><body><main>
<h1>Kies editie {e(nr)}</h1>
<p class="uitleg">{len(letters)} opties, elk met een andere speurtechniek en volledig uitgewerkt. Swipe per optie langs alle dia's. Zeg in de chat welke letter je kiest; die zet de redactie klaar voor de Ochtendpost van 07:30.</p>
<nav>{nav} · <a href="#vorige">Oplossing van gisteren</a></nav>
{''.join(optie(map_, l, aanbevolen) for l in letters)}
<section class="vorige" id="vorige"><h2>Morgen 07:30: oplossing van gisteren (editie {vd['editie']:03d}, {e(vd['plaats'])})</h2>
{'<p>Als story, plus deze reactie onder de post van gisteren.</p><div class="rij"><img src="vorige/03-oplossing.jpg" alt="Oplossing editie ' + format(vd['editie'], '03d') + '"></div>' if klassiek else ''}
<h3>Tekst</h3><pre>{e(lees(map_, 'oplossing-vorige.txt'))}</pre></section>
</main></body></html>"""
    open(os.path.join(map_, "index.html"), "w", encoding="utf-8").write(page)
    print("OK:", os.path.join(map_, "index.html"))


if __name__ == "__main__":
    main()
