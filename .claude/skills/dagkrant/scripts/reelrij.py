#!/usr/bin/env python3
"""De wachtrij van Reels: reels/wachtrij.json. Gebruik vanuit de repo-root.

  python3 .claude/skills/dagkrant/scripts/reelrij.py lijst                 de wachtrij op volgorde, met per Reel of hij klaar is
  python3 .claude/skills/dagkrant/scripts/reelrij.py keur                  controleert de hele wachtrij; eindigt met OK of met wat er niet klopt
  python3 .claude/skills/dagkrant/scripts/reelrij.py volgende [commit]     de Reel die aan de beurt is, als JSON met de adressen voor Instagram
                                                                             (alleen als schakelaar "reels" aan staat; --proef voor één proef-Reel)
  python3 .claude/skills/dagkrant/scripts/reelrij.py geplaatst 003-d MEDIA_ID PERMALINK      schuift hem door naar 'geplaatst'
  python3 .claude/skills/dagkrant/scripts/reelrij.py voegtoe 012 c [--haak ".."] [--nieuws ".."] [--tellen 15] [--voorrang]
  python3 .claude/skills/dagkrant/scripts/reelrij.py haalweg 012-c         uit de wachtrij (de map blijft staan)
  python3 .claude/skills/dagkrant/scripts/reelrij.py maak [--opnieuw]      maakt elke Reel in de wachtrij die nog geen reel.mp4 heeft
  python3 .claude/skills/dagkrant/scripts/reelrij.py maak 010-c 011-j      maakt alleen die opnieuw (na een andere haak of nieuwszin)
  python3 .claude/skills/dagkrant/scripts/reelrij.py geschikt 012          welke versies van die avond kunnen een Reel worden

Aan de beurt is de bovenste met voorrang (de verse Reel van vannacht), anders de bovenste van de wachtrij (de voorraad).
Een Reel die niet door de keuring komt wordt overgeslagen en gemeld; hij gaat nooit online. Dat geldt ook voor een versie
die al als ochtendpost of als Reel is geplaatst, en voor nieuws dat al in een ochtendpost of een Reel zat.
Zolang "reels" in schakelaars.json niet op true staat geeft 'volgende' niets: dan gaat er geen Reel online."""
import argparse, datetime, json, pathlib, re, subprocess, sys, zoneinfo

HIER = pathlib.Path(__file__).resolve().parent
RIJ = pathlib.Path("reels") / "wachtrij.json"
RAW = "https://raw.githubusercontent.com/Dader-van-de-Dag/redactie"
BESTANDEN = ("reel.mp4", "omslag.jpg", "keurblad.jpg", "caption.txt", "reactie.txt", "reel.json")
MIN_VOORRAAD = 3
NIEUWSBRONNEN = HIER.parent / "references" / "nieuwsbronnen.json"
ACCOUNT = re.compile(r"[a-z0-9_](?:[a-z0-9._]{0,28}[a-z0-9_])?")


def aan(naam):
    """Staat deze schakelaar aan? (schakelaars.json in de repo-root; alleen true telt)"""
    try: return json.load(open("schakelaars.json", encoding="utf-8")).get(naam) is True
    except (OSError, ValueError, AttributeError): return False


def accounts():
    """references/nieuwsbronnen.json als ({naam van de bron in kleine letters: account}, {namen die niet genoemd willen worden})."""
    try: b = json.load(open(NIEUWSBRONNEN, encoding="utf-8"))
    except (OSError, ValueError): return {}, set()
    if not isinstance(b, dict) or not isinstance(b.get("accounts", {}), dict): return {}, set()
    namen = {n.strip().casefold(): a["instagram"] for n, a in b.get("accounts", {}).items() if isinstance(a, dict) and isinstance(a.get("instagram"), str)}
    niet = b.get("niet_noemen", [])
    return namen, {str(n).strip().casefold() for n in (niet if isinstance(niet, list) else [])}


def met_account(tekst):
    """Schakelaar bron_vermelding: zet het Instagram-account achter de naam van de bron in het bijschrift,
    "Bron: Omroep Brabant (@omroepbrabant), 21 december 2026." Alleen als de bron met een nagekeken account in references/nieuwsbronnen.json staat
    en niet bij niet_noemen. Geeft (tekst, account); zonder account blijft de tekst zoals hij was.
    Klopt de lijst niet (keur_accounts), dan wordt niemand genoemd."""
    if keur_accounts(): return tekst, ""
    namen, niet = accounts()
    m = re.search(r"Bron: (?P<naam>[^,\n]+?)(?=,|\.?[ \t]*$)", tekst, flags=re.M)
    if not m: return tekst, ""
    naam = m.group("naam").strip().casefold(); account = namen.get(naam, "")
    if not account or naam in niet or not ACCOUNT.fullmatch(account): return tekst, ""
    return tekst[:m.end("naam")] + f" (@{account})" + tekst[m.end("naam"):], account


def keur_accounts():
    """Wat er niet klopt aan references/nieuwsbronnen.json. Een account telt pas als erbij staat op welke pagina van de bron zelf
    de link naar Instagram stond (via) en wanneer dat is nagekeken."""
    if not NIEUWSBRONNEN.is_file(): return []
    try: b = json.load(open(NIEUWSBRONNEN, encoding="utf-8"))
    except (OSError, ValueError) as ex: return [f"nieuwsbronnen.json is niet te lezen of geen geldige JSON: {ex}"]
    if not isinstance(b, dict) or not isinstance(b.get("accounts", {}), dict) or not isinstance(b.get("niet_noemen", []), list):
        return ["nieuwsbronnen.json: 'accounts' moet per naam de gegevens geven en 'niet_noemen' moet een lijst zijn"]
    fout = []
    for naam, a in b.get("accounts", {}).items():
        if not isinstance(a, dict) or not isinstance(a.get("instagram"), str) or not ACCOUNT.fullmatch(a["instagram"]): fout.append(f"nieuwsbronnen.json: {naam} heeft geen geldige accountnaam")
        elif not str(a.get("via", "")).startswith("https://") or not a.get("nagekeken"): fout.append(f"nieuwsbronnen.json: bij {naam} ontbreekt 'via' (de pagina van de bron zelf) of 'nagekeken' (de datum)")
    return fout


def lees():
    try: return json.load(open(RIJ, encoding="utf-8"))
    except OSError: return dict(uitleg="Wachtrij van Reels. Zie SKILL.md, modus Reel plaatsen.", wachtrij=[], geplaatst=[])


def schrijf(r):
    RIJ.parent.mkdir(exist_ok=True)
    RIJ.write_text(json.dumps(r, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def map_van(bron):
    return pathlib.Path("reels") / bron.lower()


def bronmap(bron):
    nr, letter = bron.lower().split("-")
    return pathlib.Path("kandidaten") / nr, letter


def info(p):
    try: return json.load(open(p, encoding="utf-8"))
    except (OSError, ValueError): return {}


def maak_een(item):
    """Eén Reel in een eigen Python-proces: elke avond heeft zijn eigen tekenfuncties."""
    kmap, letter = bronmap(item["bron"])
    cmd = [sys.executable, str(HIER / "reel.py"), str(kmap), letter, "--uit", str(map_van(item["bron"]))]
    for k in ("haak", "nieuws", "tellen"):
        if item.get(k): cmd += [f"--{k}", str(item[k])]
    if item.get("zonder_oplossing"): cmd.append("--zonder-oplossing")
    return subprocess.run(cmd).returncode == 0


def versie(bron):
    kmap, letter = bronmap(bron)
    return info(kmap / letter / "info.json")


def al_geplaatst(r):
    """Wat niet nog een keer mag: (plaats, techniek) van elke ochtendpost, elke Reel die al online staat,
    en het nieuws (de link naar de bron) dat al in een ochtendpost of een Reel zat."""
    ed = [e for e in (info(q / "info.json") for q in sorted(pathlib.Path("edities").glob("[0-9]*")) if q.is_dir()) if e]
    reels = {g["bron"].lower() for g in r.get("geplaatst", [])}
    nieuws = {e["url"] for e in ed if e.get("url")} | {u for u in (versie(b).get("url") for b in reels) if u}
    return {(e.get("plaats"), e.get("techniek")) for e in ed}, reels, nieuws


def keur_een(item, posts, reels, nieuws, bestanden=True):
    """Wat er niet klopt aan één Reel in de wachtrij. Een lege lijst = hij mag online.
    bestanden=False kijkt alleen of deze versie nog een Reel mag worden (vóór het maken)."""
    b = item["bron"].lower(); m = map_van(b); fout = []
    if b in reels: fout.append("is al als Reel geplaatst")
    bron = versie(b)
    if not bron: return fout + [f"de versie kandidaten/{b.replace('-', '/')} bestaat niet"]
    if (bron.get("plaats"), bron.get("techniek")) in posts: fout.append("is al als ochtendpost geplaatst")
    elif bron.get("url") and bron["url"] in nieuws and b not in reels: fout.append("hetzelfde nieuws zat al in een ochtendpost of een Reel")
    if not bestanden: return fout
    for f in BESTANDEN:
        if not (m / f).is_file() or (m / f).stat().st_size == 0: fout.append(f"{f} ontbreekt (draai: reelrij.py maak)")
    v = info(m / "reel.json")
    if v and v.get("ok") is not True: fout.append(f"afgekeurd door de Reel-maker: {'; '.join(v.get('fout', []))}")
    if v and v.get("bron", "").lower() != b: fout.append(f"reel.json hoort bij {v.get('bron')}")
    for k in ("haak", "nieuws"):
        if v and item.get(k) and v.get("teksten", {}).get(k) != item[k]: fout.append(f"{k} in de wachtrij is anders dan in de Reel (draai: reelrij.py maak {b})")
    return fout


def keur(r):
    gezet = al_geplaatst(r); fout = []; gezien = set(); verhaal = {}
    for item in r["wachtrij"]:
        b = item["bron"].lower()
        if b in gezien: fout.append(f"{b}: staat twee keer in de wachtrij")
        gezien.add(b)
        fout += [f"{b}: {f}" for f in keur_een(item, *gezet)]
        u = versie(b).get("url")
        if u and u in verhaal: fout.append(f"{b}: hetzelfde nieuws als {verhaal[u]} in de wachtrij (één van de twee weghalen)")
        if u: verhaal.setdefault(u, b)
    if len(r["wachtrij"]) < MIN_VOORRAAD: fout.append(f"nog maar {len(r['wachtrij'])} Reels in de wachtrij (minstens {MIN_VOORRAAD})")
    return fout + keur_accounts()


def volgende(r):
    """Geeft (de eerste Reel die door de keuring komt, wat er is overgeslagen en waarom)."""
    gezet = al_geplaatst(r); over = []
    for item in sorted(r["wachtrij"], key=lambda i: not i.get("voorrang")):   # voorrang eerst, verder de volgorde van de wachtrij
        f = keur_een(item, *gezet)
        if not f: return item, over
        over.append(f"{item['bron'].lower()}: {'; '.join(f)}")
    return None, over


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("wat", choices=["lijst", "keur", "volgende", "geplaatst", "voegtoe", "haalweg", "maak", "geschikt"])
    ap.add_argument("rest", nargs="*"); ap.add_argument("--opnieuw", action="store_true"); ap.add_argument("--voorrang", action="store_true")
    ap.add_argument("--haak"); ap.add_argument("--nieuws"); ap.add_argument("--tellen", type=int); ap.add_argument("--proef", action="store_true")
    a = ap.parse_args(); r = lees()
    if a.wat == "lijst":
        gezet = al_geplaatst(r)
        for n, item in enumerate(sorted(r["wachtrij"], key=lambda i: not i.get("voorrang")), 1):
            v = info(map_van(item["bron"]) / "reel.json"); f = keur_een(item, *gezet)
            print(f"{n:2d}. {item['bron'].lower()}  {v.get('techniek', '?'):18s} {v.get('plaats', '?'):16s} {v.get('duur', '?')} s  {'voorrang  ' if item.get('voorrang') else ''}{'klaar' if not f else 'NIET KLAAR: ' + '; '.join(f)}")
        print(f"Geplaatst: {len(r.get('geplaatst', []))}")
    if a.wat == "keur":
        f = keur(r); print("\n".join(f) if f else f"OK: {len(r['wachtrij'])} Reels in de wachtrij, allemaal compleet"); sys.exit(bool(f))
    if a.wat == "volgende":
        if not (aan("reels") or a.proef):
            raise SystemExit('schakelaar "reels" staat uit: er gaat geen Reel online. Alleen de eigenaar zet hem aan. '
                             "(--proef is voor één proef-Reel waar de eigenaar zelf om vroeg.)")
        item, over = volgende(r)
        if not item: raise SystemExit("geen Reel die geplaatst kan worden" + ("; overgeslagen: " + " | ".join(over) if over else "; de wachtrij is leeg"))
        commit = a.rest[0] if a.rest else "main"; m = map_van(item["bron"]); v = info(m / "reel.json"); rest = len(r["wachtrij"]) - 1
        caption = (m / "caption.txt").read_text(encoding="utf-8").strip(); extra = {}
        let_op = [f"nog maar {rest} Reels over na deze: meld het de eigenaar"] if rest < MIN_VOORRAAD else []
        if aan("bron_vermelding"):
            lijstfout = keur_accounts()
            if lijstfout: let_op.append("de bron is niet genoemd, want de lijst met accounts klopt niet: " + "; ".join(lijstfout))
            else: caption, account = met_account(caption); extra = dict(genoemd_account=account)
        print(json.dumps(dict(bron=item["bron"].lower(), map=m.as_posix(), keurblad=(m / "keurblad.jpg").as_posix(), techniek=v.get("techniek"), duur=v.get("duur"),
                              video_url=f"{RAW}/{commit}/{m.as_posix()}/reel.mp4", cover_url=f"{RAW}/{commit}/{m.as_posix()}/omslag.jpg",
                              caption=caption, **extra, reactie=(m / "reactie.txt").read_text(encoding="utf-8").strip(),
                              is_ai_generated=True, share_to_feed=True, overgeslagen=over, nog_in_wachtrij=rest,
                              let_op=" | ".join(let_op)), ensure_ascii=False, indent=1))
    if a.wat == "geplaatst":
        bron, media_id, permalink = a.rest
        item = next((i for i in r["wachtrij"] if i["bron"].lower() == bron.lower()), None)
        if not item: raise SystemExit(f"{bron} staat niet in de wachtrij")
        r["wachtrij"].remove(item)
        vandaag = datetime.datetime.now(zoneinfo.ZoneInfo("Europe/Amsterdam")).strftime("%Y-%m-%d")
        r.setdefault("geplaatst", []).append(dict(bron=item["bron"], datum=vandaag, media_id=media_id, permalink=permalink))
        schrijf(r); print(f"{bron} staat bij geplaatst; nog {len(r['wachtrij'])} in de wachtrij")
    if a.wat == "voegtoe":
        nr, letter = a.rest; bron = f"{int(nr):03d}-{letter.upper()}"
        if any(i["bron"].lower() == bron.lower() for i in r["wachtrij"]): raise SystemExit(f"{bron} staat al in de wachtrij")
        item = {k: v for k, v in dict(bron=bron, haak=a.haak, nieuws=a.nieuws, tellen=a.tellen, voorrang=a.voorrang or None).items() if v}
        f = keur_een(item, *al_geplaatst(r), bestanden=False)
        if f: raise SystemExit(f"{bron} is niet toegevoegd: {'; '.join(f)}")
        if not maak_een(item): raise SystemExit(f"{bron} is afgekeurd door de Reel-maker en niet toegevoegd")
        f = keur_een(item, *al_geplaatst(r))
        if f: raise SystemExit(f"{bron} is niet toegevoegd: {'; '.join(f)}")
        zelfde = [i["bron"] for i in r["wachtrij"] if versie(i["bron"]).get("url") and versie(i["bron"]).get("url") == versie(bron).get("url")]
        r["wachtrij"].insert(0, item) if a.voorrang else r["wachtrij"].append(item)
        schrijf(r); print(f"OK: {bron} toegevoegd; bekijk nu reels/{bron.lower()}/keurblad.jpg")
        if zelfde: print(f"Let op: {', '.join(zelfde)} in de wachtrij gaat over hetzelfde nieuws. Haal één van de twee weg (reelrij.py haalweg).")
    if a.wat == "haalweg":
        n = len(r["wachtrij"]); r["wachtrij"] = [i for i in r["wachtrij"] if i["bron"].lower() != a.rest[0].lower()]
        if len(r["wachtrij"]) == n: raise SystemExit(f"{a.rest[0]} staat niet in de wachtrij")
        schrijf(r); print(f"{a.rest[0]} is uit de wachtrij; nog {len(r['wachtrij'])} over")
    if a.wat == "maak":
        slecht = 0; alleen = {b.lower() for b in a.rest}
        for item in r["wachtrij"]:
            b = item["bron"].lower()
            if (b in alleen) if alleen else (a.opnieuw or not (map_van(b) / "reel.mp4").is_file()): slecht += not maak_een(item)
        sys.exit(1 if slecht else 0)
    if a.wat == "geschikt":
        sys.path.insert(0, str(HIER)); import reel
        for p in sorted((pathlib.Path("kandidaten") / f"{int(a.rest[0]):03d}").iterdir()):
            i = info(p / "info.json")
            if i: print(p.name.upper(), f"{i.get('techniek', '?'):18s}", "geschikt" if reel.REELTIJD.get(i.get("techniek"), 15) else "niet geschikt (te veel lezen of rekenen)")
