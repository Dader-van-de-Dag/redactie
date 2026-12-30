#!/usr/bin/env python3
"""Meetpunten voor het weekrapport: maakt van de cijfers uit Windsor één vaste tabel. Gebruik vanuit de repo-root.

  python3 .claude/skills/dagkrant/scripts/meet.py posts.json dagen.json            het rapport van de week t/m vandaag
  python3 .claude/skills/dagkrant/scripts/meet.py posts.json dagen.json --schrijf  zet de week ook in cijfers/weken.csv
  python3 .claude/skills/dagkrant/scripts/meet.py --velden                         de velden die je bij Windsor opvraagt
  opties: --tot 2027-01-03 (laatste dag van de week), --vorige-volgers 2 (als cijfers/weken.csv die nog niet kent)

posts.json = het antwoord van get_data met de velden per post (VELDEN_POST), over de laatste 30 dagen.
dagen.json = het antwoord van get_data met de velden per dag (VELDEN_DAG), over de laatste 30 dagen.
Allebei mogen het hele antwoord zijn of alleen de lijst onder "data".

De week: alle posts van acht dagen geleden 18:00 tot gisteren 18:00 (UTC), en voor de cijfers per dag de zeven hele dagen
tot en met gisteren. Het rapport draait op zondag eind van de middag; zo is elke post die meetelt minstens een dag oud.
Weergaven lopen na een week nog door; vergelijk daarom weken met elkaar en niet een losse post met een oude.
Week 1 is het eerste rapport na de eerste Reel, week 2 het rapport daarna, enzovoort. De doelen (DOEL) en het beslismoment
(GRENS) horen bij die weeknummers."""
import argparse, csv, datetime, json, pathlib, statistics, sys

VELDEN_POST = ["media_id", "timestamp", "media_type", "media_product_type", "media_permalink", "media_caption", "media_views", "media_reach",
               "media_like_count", "media_comments_count", "media_saved", "media_shares", "media_reel_avg_watch_time", "media_reel_skip_rate",
               "media_reel_total_watch_time"]
# Profielbezoek en nieuwe volgers per post. Neem ze mee in dezelfde aanvraag: ze werken ook met een Reel erbij (getest op 28-12-2026).
# Het rapport werkt ook zonder.
VELDEN_POST_CARROUSEL = ["media_id", "media_follows", "media_profile_visits"]
VELDEN_DAG = ["date", "views", "views_followers", "views_non_followers", "reach_1d", "reach_followers", "reach_non_followers", "followers_count"]
DOEL = {2: (75, 10), 4: (150, 25), 8: (250, 60)}      # week: (mediaan weergaven per Reel, volgers). Volgers was 30, 50 en 100; verlaagd omdat het eigen netwerk van de eigenaar niet meedoet
GRENS = dict(week=4, weergaven=50, volgers=8)         # na vier weken Reels onder allebei: andere vorm kiezen (volgers was 15)
WEKEN = pathlib.Path("cijfers") / "weken.csv"
KOLOMMEN = ["tot", "week", "volgers", "volgers_erbij", "reels", "reel_weergaven_mediaan", "reel_kijktijd_s_mediaan", "reel_weg_binnen_3s_mediaan",
            "reel_gedeeld", "reel_bewaard", "reel_reacties", "carrousels", "carrousel_weergaven_mediaan", "weergaven_niet_volgers", "weergaven_totaal"]


def lees(pad):
    d = json.load(open(pad, encoding="utf-8"))
    return d.get("data", []) if isinstance(d, dict) else d


def getal(x):
    try: return float(x)
    except (TypeError, ValueError): return None


def tijd(s):
    return datetime.datetime.strptime(s.replace("Z", "+0000"), "%Y-%m-%dT%H:%M:%S%z")


def mediaan(lijst):
    lijst = [x for x in lijst if x is not None]
    return statistics.median(lijst) if lijst else None


def som(lijst):
    return sum(x for x in lijst if x is not None)


def rond(x, n=0):
    return "onbekend" if x is None else (f"{x:.{n}f}".replace(".", ",") if n else f"{round(x)}")


def is_reel(p):
    return str(p.get("media_product_type", "")).upper() == "REELS"


def eerste_reel(posts):
    """Datum van de eerste Reel: uit reels/wachtrij.json als die er is, anders uit de cijfers zelf."""
    try:
        g = json.load(open("reels/wachtrij.json", encoding="utf-8")).get("geplaatst", [])
        if g: return min(datetime.date.fromisoformat(x["datum"]) for x in g)
    except (OSError, ValueError, KeyError): pass
    d = [tijd(p["timestamp"]).date() for p in posts if is_reel(p) and p.get("timestamp")]
    return min(d) if d else None


def reel_namen():
    """media_id -> (bron, duur in seconden, techniek) van de Reels die via de wachtrij geplaatst zijn."""
    uit = {}
    try: g = json.load(open("reels/wachtrij.json", encoding="utf-8")).get("geplaatst", [])
    except (OSError, ValueError): g = []
    for x in g:
        try: v = json.load(open(pathlib.Path("reels") / x["bron"].lower() / "reel.json", encoding="utf-8"))
        except (OSError, ValueError): v = {}
        uit[str(x.get("media_id"))] = (x["bron"].lower(), v.get("duur"), v.get("techniek"))
    return uit


def vorige_week(tot):
    """De laatste regel in cijfers/weken.csv van vóór deze week."""
    try: rijen = list(csv.DictReader(open(WEKEN, encoding="utf-8")))
    except OSError: return None
    rijen = [r for r in rijen if r.get("tot", "") < tot.isoformat()]
    return rijen[-1] if rijen else None


def meet(posts, dagen, tot, vorige_volgers=None):
    """Rekent de week uit. Geeft een dict met de cijfers; tekst() maakt er het rapport van."""
    eind = datetime.datetime.combine(tot - datetime.timedelta(days=1), datetime.time(18, 0), datetime.timezone.utc)
    begin = eind - datetime.timedelta(days=7)
    week = [p for p in posts if p.get("timestamp") and begin < tijd(p["timestamp"]) <= eind]
    reels = [p for p in week if is_reel(p)]; car = [p for p in week if not is_reel(p)]
    per_dag = {}
    for d in dagen:                                    # Windsor geeft soms twee regels voor één dag: samenvoegen
        for k, v in d.items():
            if v is not None: per_dag.setdefault(d["date"], {})[k] = v
    dagen_week = [v for k, v in sorted(per_dag.items()) if tot - datetime.timedelta(days=7) <= datetime.date.fromisoformat(k) < tot]   # zeven hele dagen
    volgers = next((getal(v["followers_count"]) for k, v in sorted(per_dag.items(), reverse=True) if v.get("followers_count") is not None), None)
    v = vorige_week(tot)
    if vorige_volgers is None and v and getal(v.get("volgers")) is not None: vorige_volgers = getal(v["volgers"])
    start = eerste_reel(posts)
    weeknr = 0 if not start or start >= tot else -(-(tot - start).days // 7)     # hele weken sinds de eerste Reel, naar boven afgerond
    kijk = [getal(p.get("media_reel_avg_watch_time")) for p in reels]
    kijk = [x / 1000 if x is not None and x > 300 else x for x in kijk]      # Instagram geeft milliseconden
    weg = [getal(p.get("media_reel_skip_rate")) for p in reels]
    weg = [x * 100 if x is not None and x <= 1 else x for x in weg]           # als breuk of als procent: altijd procent
    namen = reel_namen()
    uitkijk = [k / namen[str(p.get("media_id"))][1] * 100 for p, k in zip(reels, kijk) if k is not None and namen.get(str(p.get("media_id")), (0, 0, 0))[1]]
    op_weergaven = sorted(reels, key=lambda p: getal(p.get("media_views")) or 0)
    niet = som(getal(d.get("views_non_followers")) for d in dagen_week); totaal = som(getal(d.get("views")) for d in dagen_week)
    erbij = None if volgers is None or vorige_volgers is None else volgers - vorige_volgers
    return dict(
        tot=tot, week=weeknr, volgers=volgers, volgers_erbij=erbij, reels=len(reels), carrousels=len(car),
        reel_weergaven=mediaan(getal(p.get("media_views")) for p in reels), reel_kijktijd=mediaan(kijk), reel_uitkijk=mediaan(uitkijk), reel_weg=mediaan(weg),
        reel_gedeeld=som(getal(p.get("media_shares")) for p in reels), reel_bewaard=som(getal(p.get("media_saved")) for p in reels),
        reel_reacties=som(getal(p.get("media_comments_count")) for p in reels), reel_weergaven_totaal=som(getal(p.get("media_views")) for p in reels),
        car_weergaven=mediaan(getal(p.get("media_views")) for p in car),
        car_profiel=som(getal(p.get("media_profile_visits")) for p in car) if any(p.get("media_profile_visits") is not None for p in car) else None,
        car_gedeeld=som(getal(p.get("media_shares")) for p in car), car_bewaard=som(getal(p.get("media_saved")) for p in car),
        niet_volgers=niet, weergaven=totaal, beste=op_weergaven[-1] if reels else None, slechtste=op_weergaven[0] if len(reels) > 1 else None, namen=namen)


def naam(p, namen):
    b = namen.get(str(p.get("media_id")))
    return f"{b[0]} {b[2] or ''}".strip() if b else (p.get("media_caption") or "").split("\n")[0][:60]


def tekst(m):
    """Het rapport: elke week dezelfde regels, zodat je weken naast elkaar kunt leggen."""
    w = m["week"]; r = []
    r.append(f"Weekrapport t/m {m['tot'].strftime('%d-%m-%Y')} · " + (f"week {w} met Reels" if w else "nulmeting, nog geen Reels"))
    erbij = "" if m["volgers_erbij"] is None else f" ({m['volgers_erbij']:+.0f} deze week)"
    r.append(f"1. Volgers: {rond(m['volgers'])}{erbij}")
    if m["reels"]:
        r.append(f"2. Reels: {m['reels']} geplaatst · mediaan {rond(m['reel_weergaven'])} weergaven per Reel")
        kijk = f"{rond(m['reel_kijktijd'], 1)} s" + (f" ({rond(m['reel_uitkijk'])}% van de Reel)" if m["reel_uitkijk"] is not None else "")
        r.append(f"3. Blijven kijken: mediaan {kijk} · {rond(m['reel_weg'])}% swipet binnen 3 tellen weg")
        per = m["reel_gedeeld"] / m["reel_weergaven_totaal"] * 1000 if m["reel_weergaven_totaal"] else None
        r.append(f"4. Doorgestuurd: {rond(m['reel_gedeeld'])} keer ({rond(per, 1)} per 1000 weergaven) · bewaard {rond(m['reel_bewaard'])} · reacties {rond(m['reel_reacties'])}")
    else:
        r += ["2. Reels: 0 geplaatst", "3. Blijven kijken: nog geen Reels", "4. Doorgestuurd: nog geen Reels"]
    aandeel = f" ({rond(m['niet_volgers'] / m['weergaven'] * 100)}% van alle {rond(m['weergaven'])} weergaven)" if m["weergaven"] else ""
    r.append(f"5. Nieuwe ogen: {rond(m['niet_volgers'])} weergaven van niet-volgers{aandeel}")
    if m["volgers_erbij"] is not None and m["niet_volgers"]:
        r.append(f"6. Van kijker naar volger: {rond(m['volgers_erbij'] / m['niet_volgers'] * 1000, 1)} nieuwe volgers per 1000 weergaven van niet-volgers")
    else:
        r.append("6. Van kijker naar volger: nog niet te berekenen")
    profiel = "" if m["car_profiel"] is None else f"{rond(m['car_profiel'])} profielbezoeken · "
    r.append(f"7. Carrousels: {m['carrousels']} geplaatst · mediaan {rond(m['car_weergaven'])} weergaven · {profiel}"
             f"{rond(m['car_gedeeld'])} doorgestuurd · {rond(m['car_bewaard'])} bewaard")
    if m["beste"]:
        r.append(f"Beste Reel: {naam(m['beste'], m['namen'])} ({rond(getal(m['beste'].get('media_views')))} weergaven) {m['beste'].get('media_permalink', '')}")
    if m["slechtste"]:
        r.append(f"Zwakste Reel: {naam(m['slechtste'], m['namen'])} ({rond(getal(m['slechtste'].get('media_views')))} weergaven) {m['slechtste'].get('media_permalink', '')}")
    # doelen en het beslismoment
    if w:
        doelweek = next((k for k in sorted(DOEL) if w <= k), max(DOEL)); dw, dv = DOEL[doelweek]
        r.append(f"Doel voor week {doelweek}: mediaan {dw} weergaven per Reel en {dv} volgers. Nu: {rond(m['reel_weergaven'])} en {rond(m['volgers'])}.")
        if w >= GRENS["week"] and m["reel_weergaven"] is not None and m["volgers"] is not None:
            onder = m["reel_weergaven"] < GRENS["weergaven"] and m["volgers"] < GRENS["volgers"]
            r.append(f"BESLISMOMENT: na vier weken Reels onder {GRENS['weergaven']} weergaven per Reel en onder {GRENS['volgers']} volgers. Leg de eigenaar de keuze voor een andere vorm voor."
                     if onder else f"Beslismoment: boven de ondergrens ({GRENS['weergaven']} weergaven per Reel of {GRENS['volgers']} volgers), dus doorgaan.")
        else:
            r.append(f"Beslismoment in week {GRENS['week']}: onder {GRENS['weergaven']} weergaven per Reel en onder {GRENS['volgers']} volgers betekent een andere vorm kiezen.")
    else:
        (w1, (a1, b1)), *rest = sorted(DOEL.items())
        r.append(f"Doelen gaan lopen vanaf de eerste Reel: week {w1} mediaan {a1} weergaven per Reel en {b1} volgers" + "".join(f", week {k} {a} en {b}" for k, (a, b) in rest) + ".")
    return "\n".join(r)


def schrijf(m):
    """Zet of vervangt de regel van deze week in cijfers/weken.csv."""
    try: rijen = list(csv.DictReader(open(WEKEN, encoding="utf-8")))
    except OSError: rijen = []
    f = lambda x, n=0: "" if x is None else (f"{x:.{n}f}" if n else f"{round(x)}")
    nieuw = dict(tot=m["tot"].isoformat(), week=m["week"], volgers=f(m["volgers"]), volgers_erbij=f(m["volgers_erbij"]), reels=m["reels"],
                 reel_weergaven_mediaan=f(m["reel_weergaven"]), reel_kijktijd_s_mediaan=f(m["reel_kijktijd"], 1), reel_weg_binnen_3s_mediaan=f(m["reel_weg"], 1),
                 reel_gedeeld=f(m["reel_gedeeld"]), reel_bewaard=f(m["reel_bewaard"]), reel_reacties=f(m["reel_reacties"]), carrousels=m["carrousels"],
                 carrousel_weergaven_mediaan=f(m["car_weergaven"]), weergaven_niet_volgers=f(m["niet_volgers"]), weergaven_totaal=f(m["weergaven"]))
    rijen = sorted([r for r in rijen if r.get("tot") != nieuw["tot"]] + [nieuw], key=lambda r: r["tot"])
    WEKEN.parent.mkdir(exist_ok=True)
    with open(WEKEN, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=KOLOMMEN, extrasaction="ignore"); w.writeheader(); w.writerows(rijen)
    return WEKEN


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Meetpunten voor het weekrapport.")
    ap.add_argument("posts", nargs="?"); ap.add_argument("dagen", nargs="?"); ap.add_argument("--tot"); ap.add_argument("--vorige-volgers", type=float)
    ap.add_argument("--schrijf", action="store_true"); ap.add_argument("--velden", action="store_true")
    a = ap.parse_args()
    if a.velden:
        print("Per post (get_data, last_30dT):", json.dumps(VELDEN_POST)); print("Mag erbij in dezelfde aanvraag per post (profielbezoek; het rapport werkt ook zonder):", json.dumps(VELDEN_POST_CARROUSEL[1:]))
        print("Per dag (get_data, last_30dT):", json.dumps(VELDEN_DAG)); sys.exit(0)
    if not a.posts or not a.dagen: ap.error("geef posts.json en dagen.json")
    tot = datetime.date.fromisoformat(a.tot) if a.tot else datetime.date.today()
    m = meet(lees(a.posts), lees(a.dagen), tot, a.vorige_volgers)
    print(tekst(m))
    if a.schrijf: print(f"\nGeschreven: {schrijf(m)}")
