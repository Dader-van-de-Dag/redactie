#!/usr/bin/env python3
"""Proefdruk van één avond met schakelaars aan, zonder schakelaars.json om te zetten. Gebruik vanuit de repo-root:

  python3 .claude/skills/dagkrant/scripts/proefdruk.py kandidaten/011 /tmp/proef cover_vraag,slotuitdaging        alle versies
  python3 .claude/skills/dagkrant/scripts/proefdruk.py kandidaten/011 /tmp/proef cover_vraag a c                  alleen A en C

In de uitmap komen de dia's zoals ze worden als de genoemde schakelaars aan staan. Bedoeld om de eigenaar het verschil te
laten zien voordat hij kiest. De uitmap mag niet in kandidaten/, edities/ of reels/ liggen: daar staat het echte werk.
Eén avond per keer: sommige avonden passen bij het laden de tekenfuncties aan."""
import asyncio, os, pathlib, sys

HIER = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HIER))

if __name__ == "__main__":
    if len(sys.argv) < 4: raise SystemExit(__doc__)
    avond, uit, proeven, alleen = sys.argv[1], pathlib.Path(sys.argv[2]).resolve(), sys.argv[3], {l.lower() for l in sys.argv[4:]}
    repo = HIER.parents[3]
    if any(uit == m or m in uit.parents for m in (repo / "kandidaten", repo / "edities", repo / "reels")):
        raise SystemExit("kies een uitmap buiten kandidaten/, edities/ en reels/")
    os.environ["DUIF_PROEF"] = proeven
    import duif2 as d, duif3, duif4, reel  # noqa: duif3 en duif4 laden hun CSS
    onbekend = d.schakelaars() - {"reels", "reel_van_de_avond", "cover_vraag", "slotuitdaging", "bijschrift_zoekwoord", "alt_tekst", "weekrapport_meetpunten", "bron_vermelding"}
    if onbekend: raise SystemExit(f"onbekende schakelaar: {', '.join(sorted(onbekend))}")
    d.varianten = lambda z: []
    lijst = [dict(z, dag=5, sterk=3) for l, z in sorted(reel.laad(avond).items()) if not alleen or l in alleen]
    ok = True
    for r in asyncio.run(d.render(str(uit), lijst, None)):
        print(r[:230]); ok &= not r.startswith("PAST NIET")
    sys.exit(0 if ok else 1)
