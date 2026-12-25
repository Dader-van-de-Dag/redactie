#!/usr/bin/env python3
"""Detective Duif 4.0: twaalf nieuwe speurtechnieken bovenop duif2.py en duif3.py (zelfde vaste vorm).

  18 Weegschaal       drie weegschalen in balans; hoeveel op de vierde?
  19 Verstopveld      cijfers zeggen hoeveel buren iets verstoppen; onder welke letter ligt het?
  20 Rebus            plaatjes min letters geven een woord
  21 Woordzoeker      acht woorden, eentje staat er niet in
  22 Kaats de straal  spiegels; bij welke letter komt het licht eruit?
  23 Lucifers         verleg één lucifer en de som klopt
  24 Tel mee          hoeveel zijn het er, tussen de lookalikes?
  25 Wie liegt?       precies één spreekt de waarheid; wie was het?
  26 Patroon          3x3 met drie regels tegelijk; wat hoort op het vraagteken?
  27 Gedraaid         negen gedraaide vormen, één is een spiegelbeeld
  28 Spring mee       spring zoveel vakjes als er staat; welke start haalt de buit?
  29 Onderop          stapel stokken; welke ligt helemaal onderop?

Elke functie geeft (html, info), controleert zelf dat er precies één goed antwoord is, en neemt
eigen plaatjes aan zodat de puzzel bij het nieuws past. Gebruik: python3 duif4.py --test 40
"""
import collections, fractions, itertools, math, random, sys
import duif2 as d
import duif3  # laadt ook CSS3
from duif2 import emo, cirkel, e, INK, WIT, ROOD, PAPIER, SW, SH

GEEL, GROEN = "#F4C430", "#2E8B57"


def _svg(inhoud, vlak=None):
    r = f'<rect width="{SW}" height="{SH}" fill="{vlak}"/>' if vlak else ""
    return f'<svg class="bg" viewBox="0 0 {SW} {SH}">{r}{inhoud}</svg>'


def _letter(t, x, y, m=62, goed=False, dim=False):
    kleur = f"background:{ROOD};" if goed else ""
    return (f'<div class="letter" style="left:{x - m / 2:.0f}px;top:{y - m / 2:.0f}px;width:{m}px;height:{m}px;font-size:{m * .68:.0f}px;'
            f'{kleur}{"opacity:.3" if dim else ""}">{t}</div>')


def _tekst(t, x, y, b, h, px, kleur=INK, font="Abril", extra=""):
    return (f'<div style="position:absolute;left:{x:.0f}px;top:{y:.0f}px;width:{b:.0f}px;height:{h:.0f}px;display:flex;align-items:center;'
            f'justify-content:center;text-align:center;font-family:{font};font-size:{px}px;line-height:1;color:{kleur};{extra}">{t}</div>')


# ------------------------------------------------------------------ 18  WEEGSCHAAL
def _rang(rijen):
    m = [[fractions.Fraction(x) for x in r] for r in rijen]; rang = 0
    for k in range(len(m[0])):
        p = next((i for i in range(rang, len(m)) if m[i][k]), None)
        if p is None: continue
        m[rang], m[p] = m[p], m[rang]
        for i in range(len(m)):
            if i != rang and m[i][k]:
                f = m[i][k] / m[rang][k]; m[i] = [a - f * b for a, b in zip(m[i], m[rang])]
        rang += 1
    return rang


def weeg(seed, items=("1f418", "1f43b", "1f98a", "1f42d"), opl=False):
    """Vier soorten, drie weegschalen in balans. Schaal 4: hoeveel van de lichtste (items[-1]) wegen even zwaar?
    Alle drie de schalen zijn nodig: met twee ervan is het antwoord niet te vinden."""
    r = random.Random(seed)
    for _ in range(200000):
        w = [r.randint(6, 14), r.randint(3, 8), r.randint(2, 6), r.choice([1, 1, 2])]
        if len(set(w)) < 4 or w[3] != min(w) or w[0] != max(w): continue
        schalen = []
        for _s in range(40):
            v = [0] * 4
            for k in r.sample(range(4), r.choice([2, 3, 3])): v[k] = r.choice([-3, -2, -1, 1, 2, 3])
            if sum(a * b for a, b in zip(v, w)) or v in schalen or [-a for a in v] in schalen: continue
            if any(not 1 <= sum(x for x in t if x > 0) <= 4 for t in (v, [-a for a in v])): continue
            schalen.append(v)
            if len(schalen) == 3: break
        if len(schalen) < 3 or _rang(schalen) < 3: continue
        links = r.choice([[1, 0, 0, 0], [1, 1, 0, 0], [1, 0, 1, 0]])
        tot = sum(a * b for a, b in zip(links, w))
        if tot % w[3] or not 5 <= tot // w[3] <= 19: continue
        n = tot // w[3]; vraag = [*links[:3], -n]
        if any(_rang([*p, vraag]) == 2 for p in itertools.combinations(schalen, 2)): continue
        break
    else:
        raise RuntimeError("geen weegschaal")
    B, H = SW / 2, SH / 2
    lijn, uit = [], []
    for i, v in enumerate(schalen + [vraag]):
        ox, oy = (i % 2) * B, (i // 2) * H
        q = i == 3
        lijn.append(f'<rect x="{ox}" y="{oy}" width="{B}" height="{H}" fill="{("#FBE3E6" if q else "#DCE8DD" if i in (0,) else "#E9DFC6" if i == 1 else "#D5E3EA")}" stroke="{INK}" stroke-width="5"/>'
                    f'<g stroke="{INK}" stroke-width="7" stroke-linejoin="round"><path d="M{ox + B / 2} {oy + 262} L{ox + B / 2 - 44} {oy + 340} H{ox + B / 2 + 44} Z" fill="{ROOD if q else GEEL}"/>'
                    f'<path d="M{ox + 34} {oy + 256} H{ox + B - 34}" stroke-width="13" stroke-linecap="round"/></g>')
        for kant in (0, 1):
            cx = ox + (B * .27 if kant == 0 else B * .73)
            lijst = [k for k in range(4) for _ in range(v[k] if kant == 0 else -v[k]) if (v[k] > 0) == (kant == 0)]
            if q and kant == 1:
                uit.append(emo(items[3], cx + 46, oy + 196, 92) + _tekst(f"{n}×" if opl else "?×", cx - 104, oy + 140, 104, 110, 84, ROOD))
                continue
            s = {1: 116, 2: 98}.get(len(lijst), 86)
            for j, k in enumerate(lijst):
                rij, kol = divmod(j, 2); breed = 2 if len(lijst) - rij * 2 > 1 else 1
                uit.append(emo(items[k], cx + (kol - (breed - 1) / 2) * s * 1.06, oy + 244 - s / 2 - rij * s * 1.03, s))
    return _svg("".join(lijn)) + "".join(uit), dict(antwoord=str(n), uniek=True, elke_aanwijzing_nodig=True, gewichten=tuple(w), zin=f"{n} stuks houden het in balans")


# ------------------------------------------------------------------ 19  VERSTOPVELD
def _buren(c, k, r):
    return [(c[0] + a, c[1] + b) for a in (-1, 0, 1) for b in (-1, 0, 1) if (a or b) and 0 <= c[0] + a < r and 0 <= c[1] + b < k]


def verstop(seed, buit="1f381", opl=False, n=6, aantal=(8, 11), cijfers=(13, 17)):
    """Mijnenveger. Alle indelingen worden nagerekend: van de vijf letters is er één die altijd iets verstopt,
    de andere vier zijn altijd leeg. De goede letter is niet te vinden door naar één cijfer te kijken."""
    cel = [(y, x) for y in range(n) for x in range(n)]
    for extra in range(6000):
        r = random.Random(seed * 10000 + extra)
        mijn = set(r.sample(cel, r.randint(*aantal)))
        open_ = set(r.sample([c for c in cel if c not in mijn], r.randint(*cijfers)))
        eisen = {c: (set(_buren(c, n, n)) - open_, sum(b in mijn for b in _buren(c, n, n))) for c in open_}
        if any(not v for _, v in eisen.values()): continue  # geen nullen: te makkelijk
        # stap 1: wat volgt uit één cijfer tegelijk
        vast = {}; door = True
        while door:
            door = False
            for vak, v in eisen.values():
                los = [c for c in vak if c not in vast]; rest = v - sum(vast.get(c, 0) for c in vak)
                if los and rest in (0, len(los)):
                    for c in los: vast[c] = int(rest > 0)
                    door = True
        rand = sorted(set().union(*(v for v, _ in eisen.values())), key=lambda c: (c[1] + c[0], c))
        als, als_niet, tel = collections.Counter(), collections.Counter(), [0]
        stand = {}
        op_rand = {c: [(vak, v) for vak, v in eisen.values() if c in vak] for c in rand}

        def loop(i):
            if tel[0] > 60000: return
            if i == len(rand):
                tel[0] += 1
                for c in rand: (als if stand[c] else als_niet)[c] += 1
                return
            c = rand[i]
            for w in (0, 1):
                stand[c] = w
                if all(sum(stand.get(q, 0) for q in vak) <= v <= sum(stand.get(q, 1) for q in vak) for vak, v in op_rand[c]): loop(i + 1)
                del stand[c]
        loop(0)
        if tel[0] > 60000: continue
        zeker = [c for c in rand if als[c] and not als_niet[c]]; leeg = [c for c in rand if als_niet[c] and not als[c]]
        goed = [c for c in zeker if c not in vast]
        moeilijk = [c for c in leeg if c not in vast]
        if goed and len(leeg) >= 4 and len(moeilijk) >= 2: break
    else:
        raise RuntimeError("geen verstopveld")
    doel = r.choice(goed)
    r.shuffle(moeilijk)
    fout = (moeilijk + [c for c in leeg if c in vast])[:4]
    vakken = sorted([doel] + fout)
    naam = {c: "ABCDE"[i] for i, c in enumerate(vakken)}
    uit = []
    for (y, x) in cel:
        st = f"left:{8 + x * 115}px;top:{8 + y * 115}px"
        c = (y, x); binnen = ""; kl = "#8FB3A0"
        if c in open_:
            kl = "#F7F4EE"; binnen = f'<b style="position:absolute;inset:0;display:flex;align-items:center;justify-content:center;font-family:Abril;font-weight:400;font-size:74px">{eisen[c][1]}</b>'
        elif opl and c in zeker: binnen = emo(buit, 56, 56, 82)
        if c in naam and not (opl and c == doel):
            binnen += f'<b class="letter" style="left:21px;top:21px;width:70px;height:70px;font-size:48px;{"opacity:.4" if opl else ""}">{naam[c]}</b>'
        rand_ = f"outline:9px solid {ROOD};z-index:3;" if opl and c == doel else ""
        uit.append(f'<div class="rc" style="{st};background:{kl};{rand_}">{binnen}</div>')
    # uitleg zonder woorden: een cijfer 2 met twee buren
    mini = "".join(f'<rect x="{758 + (i % 3) * 68}" y="{330 + (i // 3) * 68}" width="66" height="66" fill="{"#F7F4EE" if i == 4 else "#8FB3A0"}" stroke="{INK}" stroke-width="4"/>' for i in range(9))
    htmlx = (_svg(mini, "#D9C9A6") + f'<div class="rooster">{"".join(uit)}</div>'
             + f'<div class="gezocht" style="left:768px;top:26px"><span>gezocht</span>{emo(buit, 83, 116, 108)}</div>'
             + _tekst("2", 826, 398, 66, 66, 48) + emo(buit, 791, 363, 50) + emo(buit, 927, 431, 50)
             + _tekst("Cijfer = buren met iets erin", 742, 552, 228, 160, 38, INK, "Serif4", "font-weight:700;line-height:1.12;"))
    return htmlx, dict(antwoord=naam[doel], uniek=True, indelingen=tel[0], cijfers=len(open_), zin=f"het ligt onder {naam[doel]}")


# ------------------------------------------------------------------ 20  REBUS
def rebus(delen, antwoord, opl=False, vlak="#2F5D50"):
    """delen: lijst van (emoji, WOORD, bewerking) of ("tekst", LETTERS). bewerking: "" | "-K" | "K=S" (meer met spatie).
    Een bewerking mag alleen een letter(groep) noemen die precies één keer in het woord staat. Kies plaatjes met één
    voor de hand liggende naam: dat kan de computer niet nakijken, dus leg de rebus altijd even hardop."""
    ok, stukken, kaarten = True, [], []
    nl = len(delen); per = 3 if nl > 4 else nl
    for deel in delen:
        if deel[0] == "tekst":
            stukken.append(deel[1])
            kaarten.append(f'<div class="rb"><b class="rbt">{e(deel[1])}</b></div>'); continue
        code, woord, bew = deel; w = woord
        for b in bew.split():
            oud, nieuw = (b[1:], "") if b[0] == "-" else b.split("=")
            ok &= w.count(oud) == 1; w = w.replace(oud, nieuw)
        stukken.append(w)
        # de weggehaalde letters staan doorgestreept, een ruil als K=S
        regel = " ".join(f'<s>{e(b[1:])}</s>' if b[0] == "-" else e(b) for b in bew.split())
        if opl: regel = f'<i>{e(w)}</i>'
        px = min(56, 300 / max(1, sum(len(b) + .6 for b in bew.split())))  # alles op één regel
        kaarten.append(f'<div class="rb">{emo(code, 134, 106, 158)}<b class="rbo" style="font-size:{56 if opl else px:.0f}px">{regel}</b></div>')
    ok &= "".join(stukken) == antwoord
    vak = "".join(f'<span style="{"color:" + ROOD if opl else ""}">{c if opl else ""}</span>' for c in antwoord)
    plus = f'<div class="rbs" style="grid-template-columns:repeat({per},280px)">{"".join(kaarten)}</div>'
    m = min(96, 900 / len(antwoord) - 8)
    return (f'<div style="position:absolute;inset:0;background:{vlak};display:flex;flex-direction:column;align-items:center;justify-content:space-evenly">{plus}'
            f'<div class="rba" style="--m:{m:.0f}px">{vak}</div></div>'), dict(antwoord=antwoord, uniek=ok, stukken=stukken)


# ------------------------------------------------------------------ 21  WOORDZOEKER
RICHT = [(0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)]


def _vind(g, woord, n):
    return [(y, x, a, b) for y in range(n) for x in range(n) for a, b in RICHT
            if 0 <= y + a * (len(woord) - 1) < n and 0 <= x + b * (len(woord) - 1) < n and all(g[y + a * i][x + b * i] == c for i, c in enumerate(woord))]


def woordzoeker(seed, woorden=("SLEE", "KAARS", "STER", "ENGEL", "CADEAU", "HERT", "KRANS", "MUTS"), opl=False, n=10):
    """Acht woorden (3 t/m 9 letters, geen woord in een ander). Zeven staan er precies één keer in, één niet. Alle acht richtingen,
    en van het ontbrekende woord staan wel een paar bijna-goede versies in het veld."""
    assert len(woorden) == 8 and not any(a in b or a[::-1] in b for a in woorden for b in woorden if a != b) and all(w != w[::-1] for w in woorden)
    for extra in range(3000):
        r = random.Random(seed * 10000 + extra)
        weg = r.randrange(8); g = [[None] * n for _ in range(n)]; plek = {}
        bijna = [woorden[weg][:-1] + r.choice([c for c in "AENRST" if c != woorden[weg][-1]]) for _ in range(2)]
        lijst = sorted([w for i, w in enumerate(woorden) if i != weg], key=len, reverse=True) + bijna
        dirs = RICHT[:]; r.shuffle(dirs); ok = True
        for i, w in enumerate(lijst):
            kan = []
            for y in range(n):
                for x in range(n):
                    for q, (a, b) in enumerate(dirs):
                        if 0 <= y + a * (len(w) - 1) < n and 0 <= x + b * (len(w) - 1) < n and all(g[y + a * j][x + b * j] in (None, c) for j, c in enumerate(w)):
                            kan.append(((q - i) % 8 // 3, r.random(), y, x, a, b))
            if not kan: ok = False; break
            _, _, y, x, a, b = min(kan)
            for j, c in enumerate(w): g[y + a * j][x + b * j] = c
            plek[w] = (y, x, a, b)
        if not ok: continue
        pool = "".join(woorden)
        g = [[c or r.choice(pool) for c in rij] for rij in g]
        tel = [len(_vind(g, w, n)) for w in woorden]
        if tel[weg] == 0 and all(t == 1 for i, t in enumerate(tel) if i != weg): break
    else:
        raise RuntimeError("geen woordzoeker")
    m, ox, oy = 70, 20, 20
    strepen = ""
    if opl:
        for w in lijst[:7]:
            y, x, a, b = _vind(g, w, n)[0]; L = len(w) - 1
            strepen += f'<path d="M{ox + (x + .5) * m} {oy + (y + .5) * m} L{ox + (x + b * L + .5) * m} {oy + (y + a * L + .5) * m}" stroke="{GEEL}" stroke-width="50" stroke-linecap="round" opacity=".75"/>'
    cellen = "".join(_tekst(g[y][x], ox + x * m, oy + y * m, m, m, 46) for y in range(n) for x in range(n))
    lijst_ = "".join(_letter("ABCDEFGH"[i], 768, 60 + i * 88, 52, goed=opl and i == weg, dim=opl and i != weg)
                     + _tekst(e(w), 802, 34 + i * 88, 176, 52, 30, ROOD if opl and i == weg else INK, "Plex", "font-weight:600;justify-content:flex-start;" + ("opacity:.35;" if opl and i != weg else "")) for i, w in enumerate(woorden))
    bg = _svg(f'<rect x="{ox - 6}" y="{oy - 6}" width="{n * m + 12}" height="{n * m + 12}" fill="{WIT}" stroke="{INK}" stroke-width="6"/>{strepen}', "#CFE1E6")
    return bg + cellen + lijst_, dict(antwoord="ABCDEFGH"[weg], woord=woorden[weg], uniek=True, zin=f"{woorden[weg].lower()} staat er niet in")


# ------------------------------------------------------------------ 22  KAATS DE STRAAL
def straal(seed, bron="1f526", opl=False, n=7, min_kaats=8):
    """Een lichtstraal kaatst door een veld met schuine spiegels. Zes uitgangen; één klopt."""
    m = 88; ox, oy = (SW - n * m) / 2, (SH - n * m) / 2
    def loop(sp, start, ri):
        (y, x), (a, b) = start, ri; pad = [(y - a, x - b)]; kaats = 0; gezien = set()
        while 0 <= y < n and 0 <= x < n:
            pad.append((y, x)); gezien.add((y, x))
            s = sp.get((y, x))
            if s: a, b = (-b, -a) if s == "/" else (b, a); kaats += 1
            y, x = y + a, x + b
        return pad + [(y, x)], kaats, gezien
    for extra in range(20000):
        r = random.Random(seed * 100000 + extra)
        vak = r.sample([(y, x) for y in range(n) for x in range(n)], r.randint(17, 21)); sp = {c: r.choice("/\\") for c in vak}
        rij = r.randrange(n)
        pad, k, _ = loop(sp, (rij, 0), (0, 1))
        if k < min_kaats or pad[-1] == pad[0]: continue
        einde = pad[-1]
        # foute uitgangen: waar je uitkomt als je één spiegel op de weg verkeerd leest
        mis = collections.Counter()
        for c in pad:
            if c in sp:
                q = dict(sp); q[c] = "/" if sp[c] == "\\" else "\\"
                mis[loop(q, (rij, 0), (0, 1))[0][-1]] += 1
        rand = [(-1, x) for x in range(n)] + [(n, x) for x in range(n)] + [(y, -1) for y in range(n)] + [(y, n) for y in range(n)]
        fout = [c for c, _ in mis.most_common() if c not in (einde, pad[0])]
        over = [c for c in rand if c not in fout and c not in (einde, pad[0])]; r.shuffle(over)
        uitg = [einde] + (fout + over)[:5]
        if len(fout) >= 2: break
    else:
        raise RuntimeError("geen straal")
    P = lambda c: (ox + (c[1] + .5) * m, oy + (c[0] + .5) * m)
    volg = sorted(uitg, key=lambda c: math.atan2(P(c)[1] - SH / 2, P(c)[0] - SW / 2) % math.tau)
    naam = {c: "ABCDEF"[i] for i, c in enumerate(volg)}
    s = "".join(f'<rect x="{ox + x * m}" y="{oy + y * m}" width="{m}" height="{m}" fill="{"#2B3F5C" if (x + y) % 2 else "#33496A"}"/>' for y in range(n) for x in range(n))
    s += f'<rect x="{ox}" y="{oy}" width="{n * m}" height="{n * m}" fill="none" stroke="{INK}" stroke-width="8"/>'
    if opl:
        s += f'<polyline points="{" ".join(f"{P(c)[0]:.0f},{P(c)[1]:.0f}" for c in pad)}" fill="none" stroke="{ROOD}" stroke-width="13" stroke-linejoin="round" stroke-linecap="round"/>'
    else:
        x, y = P(pad[0]); s += f'<path d="M{x} {y} H{x + m * .92} m-16 -14 l18 14 l-18 14" fill="none" stroke="{GEEL}" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/>'
    for (y, x), t in sp.items():
        cx, cy = P((y, x)); q = 32; dy = -q if t == "/" else q
        for kl, dik in ((INK, 18), ("#DDF1F7", 9)):
            s += f'<path d="M{cx - q} {cy - dy} L{cx + q} {cy + dy}" stroke="{kl}" stroke-width="{dik}" stroke-linecap="round"/>'
    x, y = P(pad[0])
    htmlx = _svg(s, "#D9C9A6") + emo(bron, x - 28, y, 92)
    for c, l in naam.items():
        a, b = P(c); a = min(max(a, ox - 34), ox + n * m + 34); b = min(max(b, oy - 30), oy + n * m + 30)
        htmlx += _letter(l, a, b, 56, goed=opl and c == einde, dim=opl and c != einde)
    return htmlx, dict(antwoord=naam[einde], uniek=len(naam) == 6, kaatsen=k, zin=f"het licht kaatst {k} keer")


# ------------------------------------------------------------------ 23  LUCIFERS
SEG = {0: "abcdef", 1: "bc", 2: "abged", 3: "abgcd", 4: "fgbc", 5: "afgcd", 6: "afgcde", 7: "abc", 8: "abcdefg", 9: "abcfgd"}
LEES = {frozenset(v): k for k, v in SEG.items()}
LEES.update({frozenset("fgcde"): 6, frozenset("abfgc"): 9, frozenset("fabc"): 7, frozenset("ef"): 1})  # andere schrijfwijzen tellen ook als leesbaar


def _lees(staat, vorm):
    """staat: {(plek, segment)}. Geeft de som als tekst als alles leesbaar is, anders None. Plek met '±': 'h' is min, 'h'+'v' is plus."""
    uit = ""
    for i, v in enumerate(vorm):
        s = frozenset(k for p, k in staat if p == i)
        if v == "=": uit += "="; continue
        if v == "±":
            if s == {"h"}: uit += "-"
            elif s == {"h", "v"}: uit += "+"
            else: return None
            continue
        if s not in LEES: return None
        uit += str(LEES[s])
    return uit


def _klopt(t):
    links, rechts = t.split("="); k = "+" if "+" in links else "-"
    if any(len(q) > 1 and q[0] == "0" for q in (*links.split(k), rechts)): return False
    a, b = map(int, links.split(k))
    return (a + b if k == "+" else a - b) == int(rechts)


def lucifers(seed, opl=False, vlak="#D9C9A6"):
    """Foute som van lucifers. Verleg er precies één (het =-teken blijft staan). Alle verzetten zijn nagerekend: er is één oplossing."""
    r = random.Random(seed)
    for _ in range(4000):
        vorm = r.choice(["DD±D=DD", "D±DD=DD", "DD±D=D", "DD±DD=DD"])
        ts = "".join(str(r.randint(0, 9)) if c == "D" else c for c in vorm).replace("±", r.choice("+-"))
        k = "+" if "+" in ts else "-"; delen = ts.replace("=", k).split(k)
        if any(len(q) > 1 and q[0] == "0" for q in delen) or _klopt(ts): continue
        staat = {(i, s) for i, c in enumerate(ts) for s in (SEG[int(c)] if c.isdigit() else {"+": "hv", "-": "h", "=": ""}[c])}
        plekken = [(i, s) for i, c in enumerate(vorm) for s in ("abcdefg" if c == "D" else "hv" if c == "±" else "")]
        opl_ = {}
        for af in staat:
            for bij in plekken:
                if bij in staat: continue
                t = _lees(staat - {af} | {bij}, vorm)
                if t and _klopt(t): opl_.setdefault(t, []).append((af, bij))
        if len(opl_) == 1 and len(next(iter(opl_.values()))) == 1:
            goed, [(af, bij)] = next(iter(opl_.items()))
            if af[0] != bij[0]: break  # binnen één cijfer schuiven is te makkelijk
    else:
        raise RuntimeError("geen luciferpuzzel")
    eind = staat - {af} | {bij}
    B = {"D": 128, "±": 112, "=": 112}; gap = 34
    sch = min(1, 880 / (sum(B[c] + gap for c in vorm) - gap)); tot = (sum(B[c] + gap for c in vorm) - gap) * sch
    def luc(x1, y1, x2, y2, rood=False, spook=False):
        L = math.dist((x1, y1), (x2, y2)); ux, uy = (x2 - x1) / L, (y2 - y1) / L
        a = (x1 + ux * 7, y1 + uy * 7); b = (x2 - ux * 7, y2 - uy * 7)
        if spook: return f'<path d="M{a[0]:.1f} {a[1]:.1f} L{b[0]:.1f} {b[1]:.1f}" stroke="{ROOD}" stroke-width="7" stroke-dasharray="12 11" opacity=".8"/>'
        return (f'<path d="M{a[0]:.1f} {a[1]:.1f} L{b[0]:.1f} {b[1]:.1f}" stroke="{INK}" stroke-width="23"/><path d="M{a[0]:.1f} {a[1]:.1f} L{b[0]:.1f} {b[1]:.1f}" stroke="{"#F2A7AF" if rood else "#F1D9A0"}" stroke-width="14"/>'
                f'<circle cx="{a[0]:.1f}" cy="{a[1]:.1f}" r="13" fill="{ROOD}" stroke="{INK}" stroke-width="5"/>')
    def lijn(x, s):
        w, h = 104, 116; x += 12
        return {"a": (x, 0, x + w, 0), "g": (x, h, x + w, h), "d": (x, 2 * h, x + w, 2 * h), "f": (x, 0, x, h), "b": (x + w, 0, x + w, h), "e": (x, h, x, 2 * h), "c": (x + w, h, x + w, 2 * h),
                "h": (x - 2, h, x + 90, h), "v": (x + 44, h - 46, x + 44, h + 46), "p": (x - 2, h - 24, x + 90, h - 24), "q": (x - 2, h + 24, x + 90, h + 24)}[s]
    s, x = "", 0
    for i, c in enumerate(vorm):
        seg = [("p", 0), ("q", 0)] if c == "=" else [(k, bij == (i, k)) for p, k in sorted(eind if opl else staat) if p == i]
        for k, rood in seg: s += luc(*lijn(x, k), rood=opl and rood)
        if opl and af[0] == i: s += luc(*lijn(x, af[1]), spook=True)
        x += B[c] + gap
    kaart = f'<rect x="14" y="150" width="{SW - 28}" height="400" rx="26" fill="{WIT}" stroke="{INK}" stroke-width="6"/>'
    bg = _svg(f'{kaart}<g transform="translate({(SW - tot) / 2:.0f} {350 - 116 * sch:.0f}) scale({sch:.3f})" fill="none" stroke-linecap="round">{s}</g>', vlak)
    onder = _tekst(goed.replace("-", " − ").replace("+", " + ").replace("=", " = ") if opl else "Van het = teken blijf je af.", 0, 590, SW, 90, 84 if opl else 46, ROOD if opl else INK, "Abril" if opl else "Serif4", "font-weight:700;" if not opl else "")
    return bg + onder, dict(antwoord=goed, som=ts, uniek=True, zin=goed.replace("-", " − ").replace("+", " + ").replace("=", " = "))


# ------------------------------------------------------------------ 24  TEL MEE
def tel(seed, doel="1f427", lokkers=("1f426", "1f986", "1f54a"), opl=False, aantal=(17, 24), totaal=62, vlak="#BFDDE4"):
    """Druk veld met door elkaar gegooide plaatjes in allerlei maten en standen. Tel alleen het doel. Elk plaatje blijft goed zichtbaar."""
    for extra in range(500):
        r = random.Random(seed * 1000 + extra); n = r.randint(*aantal); dingen = []
        for i in range(totaal):
            for _ in range(400):
                s = r.uniform(74, 122); x, y = r.uniform(s * .55, SW - s * .55), r.uniform(s * .55, SH - s * .55)
                if x < 222 and y < 236: continue  # daar hangt het opsporingsbriefje
                if all(math.dist((x, y), (a, b)) > (s + t) * .39 for a, b, t in dingen): dingen.append((x, y, s)); break
        if len(dingen) == totaal: break
    else:
        raise RuntimeError("geen telveld")
    soort = [doel] * n + [lokkers[i % len(lokkers)] for i in range(totaal - n)]; r.shuffle(soort)
    uit, nr = [], 0
    for (x, y, s), c in zip(dingen, soort):
        uit.append(emo(c, x, y, s, flip=r.random() < .5, rot=r.uniform(-38, 38), cls="dim" if opl and c != doel else ""))
        if opl and c == doel:
            nr += 1; uit.append(f'<b class="letter" style="left:{x - 25:.0f}px;top:{y - 25:.0f}px;width:50px;height:50px;font-size:32px;background:{ROOD}">{nr}</b>')
    brief = f'<div class="gezocht"><span>tel mee</span>{emo(doel, 83, 122, 112)}</div>'
    return _svg("", vlak) + "".join(uit) + brief, dict(antwoord=str(n), uniek=soort.count(doel) == n and doel not in lokkers, totaal=totaal, zin=f"{n} stuks, ik telde twee keer")


# ------------------------------------------------------------------ 25  WIE LIEGT?
def liegt(seed, koppen=("1f98a", "1f43b", "1f431", "1f99d", "1f437"), opl=False, vlak="#E3D2AE"):
    """Vijf verdachten, elk één zin. Precies één spreekt de waarheid. Er is één dader bij wie dat kan."""
    N = 5; L = "ABCDE"; alle = []
    for i in range(N):
        rest = [j for j in range(N) if j != i]
        alle += [(i, "ik niet", ())]
        alle += [(i, "was", (j,)) for j in rest] + [(i, "wasniet", (j,)) for j in rest]
        alle += [(i, "liegt", (j,)) for j in rest] + [(i, "of", q) for q in itertools.combinations(rest, 2)]
    def waar(z, dader, wv):
        i, s, a = z
        return {"ik niet": lambda: dader != i, "was": lambda: dader == a[0], "wasniet": lambda: dader != a[0], "liegt": lambda: not wv[a[0]], "of": lambda: dader in a}[s]()
    def oplos(zz):
        return [(dd, w) for dd in range(N) for w in range(N) if all(waar(z, dd, [k == w for k in range(N)]) == (z[0] == w) for z in zz)]
    r = random.Random(seed)
    for _ in range(200000):
        zz = [r.choice([z for z in alle if z[0] == i]) for i in range(N)]
        telt = collections.Counter(z[1] for z in zz)
        if len(telt) < 4 or telt["liegt"] < 1 or max(telt.values()) > 2: continue
        o = oplos(zz)
        if len(o) == 1 and o[0][0] != o[0][1]: break
    else:
        raise RuntimeError("geen leugens")
    dader, eerlijk = o[0]
    zin = lambda s, a: {"ik niet": "Ik was het niet.", "was": f"{L[a[0]]} was het." if a else "", "wasniet": f"{L[a[0]]} was het niet." if a else "",
                        "liegt": f"{L[a[0]]} liegt." if a else "", "of": f"Het was {L[a[0]]} of {L[a[1]]}." if len(a) > 1 else ""}[s]
    uit = []
    for i, s, a in zz:
        y = 16 + i * 143; g = opl and i == dader
        st = f"{e(zin(s, a))}" + (f'<em style="font:600 32px Plex;margin-left:auto;color:{GROEN if i == eerlijk else "#8A8378"}">{"waar" if i == eerlijk else "gelogen"}</em>' if opl else "")
        uit.append(f'<div style="position:absolute;left:24px;top:{y}px;width:936px;height:130px;background:{"#FBE3E6" if g else WIT};border:{9 if g else 5}px solid {ROOD if g else INK};border-radius:20px">'
                   f'{emo(koppen[i], 170, 60, 106)}<div style="position:absolute;left:250px;right:26px;top:0;bottom:0;display:flex;align-items:center;font-size:56px;font-weight:700;line-height:1">{st}</div></div>'
                   + _letter(L[i], 76, y + 65, 66, goed=g))
    return _svg("", vlak) + "".join(uit), dict(antwoord=L[dader], uniek=True, eerlijk=L[eerlijk], soorten=[z[1] for z in zz], zin=f"alleen {L[eerlijk]} sprak de waarheid")


# ------------------------------------------------------------------ 26  PATROON
KLEUR = ["#F2B8A0", "#A9D3C0", "#F4DE8E"]


def patroon(seed, items=("1f98a", "1f989", "1f994"), opl=False):
    """Drie regels tegelijk: elk dier en elke kleur één keer per rij en kolom, en de aantallen tellen op (links + midden = rechts,
    boven + midden = onder). Zes antwoorden, waarvan er precies één aan alle drie voldoet."""
    r = random.Random(seed)
    while True:
        a, b, c, dd = (r.randint(1, 3) for _ in range(4))
        T = [[a, b, a + b], [c, dd, c + dd], [a + c, b + dd, a + b + c + dd]]
        if 5 <= T[2][2] <= 6 and len({a, b, c, dd}) > 1: break
    p, q = r.sample(range(3), 3), r.sample(range(3), 3)
    M = [[(p[(y + x) % 3], q[(y - x) % 3], T[y][x]) for x in range(3)] for y in range(3)]
    goed = M[2][2]
    past = lambda o: (all(o[0] not in (M[2][i][0], M[i][2][0]) and o[1] not in (M[2][i][1], M[i][2][1]) for i in (0, 1)) and o[2] == M[2][0][2] + M[2][1][2] == M[0][2][2] + M[1][2][2])
    dier = [i for i in range(3) if i != goed[0]]; kl = [i for i in range(3) if i != goed[1]]; n2 = goed[2] - 1 if goed[2] == 6 else r.choice([goed[2] - 1, goed[2] + 1])
    opties = [goed, (r.choice(dier), goed[1], goed[2]), (goed[0], r.choice(kl), goed[2]), (goed[0], goed[1], n2), (r.choice(dier), goed[1], n2), (goed[0], r.choice(kl), n2)]
    r.shuffle(opties)
    def vak(o, x, y, m, rand=INK, dik=6, op=1):
        n = o[2]; kol = 1 if n == 1 else 2 if n <= 4 else 3; rij = math.ceil(n / kol); s = min(m * .78 / kol, m * .78 / rij, m * .6)
        ems = "".join(emo(items[o[0]], m / 2 + ((i % kol) - (min(kol, n - i // kol * kol) - 1) / 2) * s * 1.1, m / 2 + (i // kol - (rij - 1) / 2) * s * 1.1, s) for i in range(n))
        return f'<div style="position:absolute;left:{x}px;top:{y}px;width:{m}px;height:{m}px;border:{dik}px solid {rand};border-radius:16px;background:{KLEUR[o[1]]};opacity:{op}"><div style="position:absolute;inset:-{dik}px">{ems}</div></div>'
    uit = []
    for y in range(3):
        for x in range(3):
            px, py = 22 + x * 176, 104 + y * 176
            if (y, x) == (2, 2) and not opl:
                uit.append(f'<div style="position:absolute;left:{px}px;top:{py}px;width:166px;height:166px;border:7px dashed {ROOD};border-radius:16px;background:{WIT}"></div>' + _tekst("?", px, py, 166, 166, 112, ROOD))
            else: uit.append(vak(M[y][x], px, py, 166, *((ROOD, 11) if (y, x) == (2, 2) else ())))
    for i, o in enumerate(opties):
        px, py = 594 + (i % 2) * 190, 16 + (i // 2) * 240; g = o == goed
        uit.append(vak(o, px, py, 172, *((ROOD, 11) if opl and g else (INK, 6, .35 if opl else 1))) + _letter("ABCDEF"[i], px + 86, py + 188, 54, goed=opl and g, dim=opl and not g))
    lijn = f'<path d="M566 0 V{SH}" stroke="{INK}" stroke-width="5"/>'
    return _svg(f'<rect x="566" width="{SW - 566}" height="{SH}" fill="#2B3F5C"/>{lijn}', "#CFE1E6") + "".join(uit), dict(
        antwoord="ABCDEF"[opties.index(goed)], uniek=[past(o) for o in opties].count(True) == 1 and len(set(opties)) == 6, aantallen=T, zin=f"{M[2][0][2]} + {M[2][1][2]} = {goed[2]}")


# ------------------------------------------------------------------ 27  GEDRAAID
def _norm(cs):
    my, mx = min(y for y, _ in cs), min(x for _, x in cs)
    return frozenset((y - my, x - mx) for y, x in cs)


def _standen(cs):
    uit = set()
    for _ in range(4):
        cs = [(x, -y) for y, x in cs]; uit.add(_norm(cs))
    return uit


def gedraaid(seed, opl=False, kleur="#C98B4B", vlak="#CFE1E6", oog=True, cellen=(6, 7)):
    """Negen keer dezelfde hoekige vorm, elk anders gedraaid (elke hoek kan). Precies één is het spiegelbeeld."""
    for extra in range(2000):
        r = random.Random(seed * 1000 + extra)
        vorm = [(0, 0)]; n = r.randint(*cellen)
        while len(vorm) < n:
            y, x = r.choice(vorm); a, b = r.choice(RICHT[:4])
            if (y + a, x + b) not in vorm: vorm.append((y + a, x + b))
        vol = [(y, x) for y, x in vorm if {(y + 1, x), (y, x + 1), (y + 1, x + 1)} <= set(vorm)]
        spiegel = _norm([(y, -x) for y, x in vorm])
        ey = max(y for y, _ in vorm) - min(y for y, _ in vorm); ex = max(x for _, x in vorm) - min(x for _, x in vorm)
        if spiegel not in _standen(vorm) and not vol and 2 <= min(ey, ex) and max(ey, ex) <= 3: break
    else:
        raise RuntimeError("geen vorm")
    anders = r.randrange(9); hoeken = [k * 40 + r.uniform(-14, 14) for k in range(9)]; r.shuffle(hoeken)
    my, mx = sum(y for y, _ in vorm) / n, sum(x for _, x in vorm) / n
    straal_ = max(math.hypot(abs(y - my) + .5, abs(x - mx) + .5) for y, x in vorm); m = 104 / straal_
    inh = "".join(f'<rect x="{x - mx - .5:.3f}" y="{y - my - .5:.3f}" width="1" height="1"/>' for y, x in vorm)
    delen, letters = [], []
    for i in range(9):
        cx, cy = 180 + (i % 3) * 318, 126 + (i // 3) * 244; g = i == anders
        # buitenrand: eerst dik in inkt, dan de kleur eroverheen
        delen.append(f'<g transform="translate({cx} {cy}) rotate({hoeken[i]:.1f}) scale({-m if g else m:.2f} {m:.2f})"{" opacity=" + chr(34) + ".3" + chr(34) if opl and not g else ""}>'
                     f'<g fill="{INK}" stroke="{INK}" stroke-width="{12 / m:.3f}" stroke-linejoin="round">{inh}</g><g fill="{ROOD if opl and g else kleur}" stroke="{ROOD if opl and g else kleur}" stroke-width=".02">{inh}</g></g>')
        letters.append(_letter("ABCDEFGHI"[i], cx - 122, cy - 84, 54, goed=opl and g, dim=opl and not g))
    return _svg("".join(delen), vlak) + "".join(letters), dict(antwoord="ABCDEFGHI"[anders], uniek=True, cellen=n, zin="de rest is alleen gedraaid")


# ------------------------------------------------------------------ 28  SPRING MEE
def spring(seed, buit="1f4b0", opl=False, kol=7, rij=5, vlak="#9CC27A"):
    """Elk vak zegt hoeveel vakjes je springt en welke kant op. Vier starts; één komt bij de buit, drie blijven rondjes springen."""
    cel = [(y, x) for y in range(rij) for x in range(kol)]
    for extra in range(20000):
        r = random.Random(seed * 100000 + extra)
        doel = (r.randint(1, rij - 2), r.randint(2, kol - 3)); sprong = {}
        for c in cel:
            if c == doel: continue
            kan = [(a, b, k) for a, b in RICHT[:4] for k in range(1, 5) if 0 <= c[0] + a * k < rij and 0 <= c[1] + b * k < kol]
            sprong[c] = r.choice(kan)
        def loop(c):
            pad = [c]
            while c != doel:
                a, b, k = sprong[c]; c = (c[0] + a * k, c[1] + b * k)
                if c in pad: return pad + [c], False
                pad.append(c)
            return pad, True
        res = {c: loop(c) for c in cel if c != doel}
        wel = [c for c, (p, ok) in res.items() if ok and 8 <= len(p) <= 13]; niet = [c for c, (p, ok) in res.items() if not ok and len(p) >= 7]
        # alle drie de foute starts beginnen op een eigen plek, niet op elkaars pad
        if not wel or len(niet) < 3: continue
        goed = r.choice(wel); fout = []
        for c in r.sample(niet, len(niet)):
            if all(c not in res[f][0][:3] and f not in res[c][0][:3] for f in fout): fout.append(c)
            if len(fout) == 3: break
        if len(fout) == 3: break
    else:
        raise RuntimeError("geen sprongen")
    m = 136; ox, oy = (SW - kol * m) / 2, (SH - rij * m) / 2
    start = sorted([goed] + fout); naam = {c: "ABCD"[i] for i, c in enumerate(start)}
    P = lambda c: (ox + (c[1] + .5) * m, oy + (c[0] + .5) * m); pad = res[goed][0]
    s, uit = "", []
    for c in cel:
        x, y = P(c); bij = opl and c in pad
        s += f'<rect x="{x - m / 2 + 5}" y="{y - m / 2 + 5}" width="{m - 10}" height="{m - 10}" rx="18" fill="{"#FBE3E6" if bij else "#FCE9A9" if c in naam or c == doel else WIT}" stroke="{ROOD if bij else INK}" stroke-width="{8 if bij else 5}" opacity="{1 if bij or not opl else .45}"/>'
        if c == doel: uit.append(emo(buit, x, y, 98)); continue
        a, b, k = sprong[c]; hoek = {(0, 1): 0, (1, 0): 90, (0, -1): 180, (-1, 0): 270}[(a, b)]
        op = 1 if bij or not opl else .3
        s += f'<g transform="translate({x + 26} {y}) rotate({hoek})" opacity="{op}"><path d="M-24 -9 H2 V-24 L28 0 L2 24 V9 H-24 Z" fill="{INK}"/></g>'
        uit.append(_tekst(k, x - 60, y - 34, 56, 68, 66, ROOD if bij else INK, extra=f"opacity:{op};"))
        if c in naam: uit.append(_letter(naam[c], x - m / 2 + 20, y - m / 2 + 20, 48, goed=opl and c == goed, dim=opl and c != goed))
        if bij and c != goed: uit.append(_tekst(pad.index(c), x + 24, y + 22, 40, 40, 32, ROOD, "Plex", "font-weight:700;"))
    return _svg(s, vlak) + "".join(uit), dict(antwoord=naam[goed], uniek=True, sprongen=len(pad) - 1, zin=f"{len(pad) - 1} sprongen en je bent er")


# ------------------------------------------------------------------ 29  ONDEROP
STOK = ["#C8102E", "#2E6FB5", "#2E8B57", "#F4C430", "#EE8A2F", "#8E5BA6", "#4FB3BF", "#E58BB0", "#8A5A3C", "#F7F4EE", "#7A8794"]


def onderop(seed, opl=False, n=11, vlak="#EFE3C8"):
    """Elf stokken over elkaar. Precies één ligt overal onder; elke andere ligt ergens bovenop een andere stok."""
    def afst(p, s):
        (x1, y1), (x2, y2) = s; t = max(0, min(1, ((p[0] - x1) * (x2 - x1) + (p[1] - y1) * (y2 - y1)) / math.dist(*s) ** 2))
        return math.dist(p, (x1 + t * (x2 - x1), y1 + t * (y2 - y1)))
    for extra in range(400):
        # stok voor stok van onder naar boven; elke nieuwe kruist minstens één stok die er al ligt
        r = random.Random(seed * 1000 + extra); st, pts, op_eerste = [], [], 0
        for _ in range(4000):
            a, b = [(r.uniform(46, SW - 46), r.uniform(46, SH - 46)) for _ in range(2)]
            if not 430 < math.dist(a, b) < 760: continue
            if any(math.dist(p, q) < 76 for p in (a, b) for s in st for q in s): continue
            # begin (letter) en eind liggen vrij, en de nieuwe stok dekt geen letter af
            if any(afst(p, s) < 50 for p in (a, b) for s in st) or any(afst(q, (a, b)) < 50 for s in st for q in s): continue
            nieuw = [q[:3] for s in st for q in d._snijpunten([a, b], list(s))]
            if (st and not nieuw) or any(q[2] < 24 for q in nieuw): continue
            if any(math.dist(p[:2], q[:2]) < 46 for i, p in enumerate(nieuw) for q in pts + nieuw[:i]): continue
            op_eerste += bool(st) and bool(d._snijpunten([a, b], list(st[0])))
            st.append((a, b)); pts += nieuw
            if len(st) == n: break
        if len(st) == n and op_eerste >= 4 and len(pts) >= 18: break
    else:
        raise RuntimeError("geen stapel")
    einden = [s[0] for s in st]
    letters = r.sample("ABCDEFGHIJKL"[:n], n); kleur = r.sample(STOK, n)
    s = ""
    for i, (a, b) in enumerate(st):
        p = f'M{a[0]:.1f} {a[1]:.1f} L{b[0]:.1f} {b[1]:.1f}'; op = ' opacity=".28"' if opl and i else ""
        s += f'<g{op} stroke-linecap="round"><path d="{p}" stroke="{INK}" stroke-width="34"/><path d="{p}" stroke="{kleur[i]}" stroke-width="23"/></g>'
    rondjes = "".join(_letter(letters[i], *einden[i], 60, goed=opl and i == 0, dim=opl and i != 0) for i in range(n))
    return _svg(s, vlak) + rondjes, dict(antwoord=letters[0], uniek=True, kruisingen=len(pts), zin=f"stok {letters[0]} ligt overal onder")


d.CSS += f"""
.rbs{{display:grid;gap:22px 20px;justify-content:center}}
.rb{{position:relative;width:280px;height:270px;background:{WIT};border:6px solid {INK};border-radius:20px}}
.rbt{{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;font-family:Abril;font-weight:400;font-size:120px}}
.rbo{{position:absolute;left:0;right:0;bottom:8px;text-align:center;font-family:Abril;font-weight:400;font-size:56px;line-height:60px;letter-spacing:.02em;white-space:nowrap}}
.rbo s{{text-decoration-thickness:7px;text-decoration-color:{ROOD};margin:0 8px}}.rbo i{{font-style:normal;color:{ROOD}}}
.rba{{display:flex;gap:8px}}.rba span{{width:var(--m);height:calc(var(--m)*1.12);background:{PAPIER};border:5px solid {INK};border-radius:10px;display:flex;align-items:center;justify-content:center;font-family:Abril;font-size:calc(var(--m)*.74)}}
"""

def test(n):
    T = {"Weegschaal": weeg, "Verstopveld": verstop, "Woordzoeker": woordzoeker, "Kaats de straal": straal, "Lucifers": lucifers, "Tel mee": tel,
         "Wie liegt?": liegt, "Patroon": patroon, "Gedraaid": gedraaid, "Spring mee": spring, "Onderop": onderop}
    fouten = 0
    for naam, f in T.items():
        goed, ant = 0, collections.Counter()
        for s in range(1, n + 1):
            try: _, i = f(s); _, j = f(s, opl=True)
            except Exception as ex: print("  FOUT", naam, s, repr(ex)); continue
            goed += bool(i["uniek"]) and i["antwoord"] == j["antwoord"]; ant[i["antwoord"]] += 1
        fouten += n - goed
        print(f"{naam:16s} {goed}/{n} geldig, {len(ant)} verschillende antwoorden, vaakst {ant.most_common(1)}")
    return fouten


if __name__ == "__main__":
    if sys.argv[1] == "--test": sys.exit(1 if test(int(sys.argv[2])) else 0)
