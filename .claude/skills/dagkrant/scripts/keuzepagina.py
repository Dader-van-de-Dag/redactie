#!/usr/bin/env python3
"""Maakt kandidaten/NNN/index.html: de keuzepagina met opties A, B, C en de oplossing van gisteren.

Gebruik: python3 keuzepagina.py kandidaten/NNN edities/VORIGE [aanbevolen-letter]
Verwacht in kandidaten/NNN/<letter>/: editie.json, 01-cover.jpg, 02-puzzel.jpg, 03-oplossing.jpg,
caption.txt, oplossing-reactie.txt en optioneel notitie.txt (bron, leeftijd, afweging).
Publiceer daarna index.html met alle JPEG's (zelfde relatieve paden) als artifact.
"""
import html, json, os, shutil, sys

e = lambda s: html.escape(str(s), quote=True)


def optie(map_, letter, aanbevolen):
    d = json.load(open(os.path.join(map_, letter, "editie.json"), encoding="utf-8"))
    lees = lambda f: open(os.path.join(map_, letter, f), encoding="utf-8").read().strip() if os.path.exists(os.path.join(map_, letter, f)) else ""
    o, b = d["oplossing"], d["bron"]
    imgs = "".join(f'<img src="{letter}/{f}" alt="{e(n)} optie {letter.upper()}" loading="lazy">'
                   for f, n in (("01-cover.jpg", "Cover"), ("02-puzzel.jpg", "Puzzel"), ("03-oplossing.jpg", "Oplossing")))
    clues = "".join(f"<li>{e(a)}</li>" for a in d["aanwijzingen"])
    uitleg = "".join(f"<li>{e(u)}</li>" for u in o["uitleg"])
    badge = '<span class="tip">Aanrader</span>' if letter == aanbevolen else ""
    return f"""<section class="optie" id="optie-{letter}">
<header><span class="letter">{letter.upper()}</span><div><h2>De Krant van {e(d['plaats'])} {badge}</h2>
<p class="kop">{e(d['kop'])} · {e(len(d['aanwijzingen']))} aanwijzingen</p></div></header>
<p class="bron">Naar {e(b['medium'])}, {e(b['datum'])} · echte plaats {e(b['echte_plaats'])} · <a href="{e(b['url'])}">bericht</a></p>
{f'<p class="notitie">{e(lees("notitie.txt"))}</p>' if lees("notitie.txt") else ''}
<div class="rij">{imgs}</div>
<details><summary>Puzzel en oplossing als tekst</summary>
<p><b>Intro:</b> {e(d['intro'])}</p><ol>{clues}</ol>
<p><b>Dader:</b> {e(o['dader'])}, {e(o['plek_zin'])}.</p><ol>{uitleg}</ol></details>
<h3>Caption</h3><pre>{e(lees('caption.txt'))}</pre>
<h3>Reactie bij de oplossing (overmorgen)</h3><pre>{e(lees('oplossing-reactie.txt'))}</pre>
</section>"""


def main():
    map_, vorige = sys.argv[1], sys.argv[2]
    aanbevolen = sys.argv[3].lower() if len(sys.argv) > 3 else ""
    letters = sorted(l for l in os.listdir(map_) if len(l) == 1 and os.path.isdir(os.path.join(map_, l)))
    eerste = json.load(open(os.path.join(map_, letters[0], "editie.json"), encoding="utf-8"))
    vd = json.load(open(os.path.join(vorige, "editie.json"), encoding="utf-8"))
    os.makedirs(os.path.join(map_, "vorige"), exist_ok=True)
    shutil.copy(os.path.join(vorige, "03-oplossing.jpg"), os.path.join(map_, "vorige", "03-oplossing.jpg"))
    reactie = open(os.path.join(map_, "oplossing-vorige.txt"), encoding="utf-8").read().strip() if os.path.exists(os.path.join(map_, "oplossing-vorige.txt")) else ""
    nr = f"{eerste['editie']:03d}"
    nav = " · ".join(f'<a href="#optie-{l}">Optie {l.upper()}</a>' for l in letters)
    page = f"""<!DOCTYPE html><html lang="nl"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Kies editie {nr}</title>
<meta name="claude:search" content="Keuzepagina van de redactie: drie volledig uitgewerkte puzzelposts voor morgen naast elkaar, met cover, puzzel, oplossing, caption en reactietekst, plus de oplossing van de vorige post. Je kiest één optie. Krantenstijl in zwart, crème en rood.">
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
details{{margin:12px 0}}summary{{cursor:pointer;font-weight:600;min-height:44px;display:flex;align-items:center}}
</style></head><body><main>
<h1>Kies de editie van {e(eerste['datum'])}</h1>
<p class="uitleg">Drie opties, volledig uitgewerkt. Zeg in de chat welke letter je kiest; die zet de redactie dan klaar voor de Ochtendpost van 07:30. Swipe per optie langs cover, puzzel en oplossing.</p>
<nav>{nav} · <a href="#vorige">Oplossing van gisteren</a></nav>
{''.join(optie(map_, l, aanbevolen) for l in letters)}
<section class="vorige" id="vorige"><h2>Ook morgen 07:30: oplossing editie {vd['editie']:03d} ({e(vd['plaats'])})</h2>
<p>Als story, plus deze reactie onder de post van gisteren.</p>
<div class="rij"><img src="vorige/03-oplossing.jpg" alt="Oplossing editie {vd['editie']:03d}"></div>
<h3>Tekst</h3><pre>{e(reactie)}</pre></section>
</main></body></html>"""
    open(os.path.join(map_, "index.html"), "w", encoding="utf-8").write(page)
    print("OK:", os.path.join(map_, "index.html"))


if __name__ == "__main__":
    main()
