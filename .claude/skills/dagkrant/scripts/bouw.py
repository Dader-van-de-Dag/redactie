"""Rendert de versies van één avond naar kandidaten/NNN/<letter>/ met info.json. Gebruik vanuit kandidaten/NNN/maak.py:

    import bouw; bouw.bouw(HIER, L)              alles, of alleen de letters op de opdrachtregel: python3 maak.py c f

L is een lijst met per versie: nr ("011-A"), techniek, plaats, kop, vraag, vraag2, ballon, ballon2, maak, held, echt_plaats, nieuws, bron, url.
Mag erbij: tellen (seconden voor "Lukt het in 15 seconden?", anders het aantal van de soort) en alt (één zin die de tekening beschrijft,
voor de alt-tekst). Zie references/voorbeeld-maak.py. Wat schakelaars.json aanzet staat in SKILL.md onder Schakelaars."""
import asyncio, json, pathlib, shutil, sys
import duif2 as d
import duif3, duif4  # noqa: laden hun CSS

d.varianten = lambda z: []


def bouw(hier, lijst, alleen=None):
    hier = pathlib.Path(hier); alleen = {a.lower() for a in (sys.argv[1:] if alleen is None else alleen)}
    lijst = [dict(z, dag=5, sterk=3) for z in lijst if not alleen or z["nr"][-1].lower() in alleen]
    for z in lijst:  # emo() tekent een ontbrekend plaatje als niets: eerst nakijken
        for code in [z.get("held", "")]:
            assert not code or code.startswith("svg:") or (d.TW / f"{code}.svg").exists(), f"{z['nr']}: plaatje {code} ontbreekt"
        if "maak" in z:
            for stuk in z["maak"](False)[0].split(f"file://{d.TW}/")[1:]:
                f = stuk.split('"')[0]; assert (d.TW / f).exists(), f"{z['nr']}: plaatje {f} ontbreekt in assets/twemoji"
    tmp = hier / "_render"; ok = True
    for r in asyncio.run(d.render(str(tmp), lijst, None)):
        print(r); ok &= not r.startswith("PAST NIET")
    for z in lijst:
        doel = hier / z["nr"][-1].lower(); doel.mkdir(exist_ok=True)
        for f in doel.glob("*.jpg"): f.unlink()
        for f in sorted(tmp.glob(f"{z['nr']}-*.jpg")): f.rename(doel / f.name.replace(z["nr"] + "-", ""))
        extra = d.paginas_van(z, None)[1]
        info = {k: z.get(k, "") for k in ("techniek", "plaats", "kop", "echt_plaats", "nieuws", "bron", "url")}
        info["vraag"] = z.get("vraag") or extra.get("vraag", "")
        info["controle"] = {k: v for k, v in extra.items() if k not in ("indeling", "doel")}
        aan = d.schakelaars()   # proeven voor meer bereik; staan uit tot de eigenaar ze aanzet (schakelaars.json)
        if "bijschrift_zoekwoord" in aan:
            info["zoekregel"] = d.zoekregel(z["techniek"], info["vraag"], d.tellen_van(z)); info["hashtags"] = d.hashtags(z["techniek"])
        if "alt_tekst" in aan:
            json.dump(d.alt_teksten(z, extra, sorted(f.name for f in doel.glob("*.jpg"))), open(doel / "alt.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        json.dump(info, open(doel / "info.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=list)
    shutil.rmtree(tmp)
    return ok
