#!/usr/bin/env python3
"""Detective Duif 3.0: vijf nieuwe speurtechnieken bovenop duif2.py (zelfde vaste vorm).

  10 Reken mee      emoji-sommen met een valkuil (aantallen per tegel, keer voor plus)
  11 Doolhof        vier ingangen, maar één weg leidt naar de buit
  12 Kerstsudoku    6x6 met 6 plaatjes; wat hoort op het vraagteken?
  13 Wie woont waar? vier huizen, beeldaanwijzingen, wie heeft de buit?
  14 Welk stukje past? uitgeknipt stuk uit een drukke plaat; drie stukjes zijn net fout
  15 Verschillen    twee keer dezelfde plaat met zeven verschillen (eigen scène per zaak)
  16 Kubus          welke van zes kubussen vouw je van deze bouwplaat?
  17 Beeldcode      kraak de code zonder sleutel: haal de letters uit drie plaatjes

Elke functie geeft (html, info) en controleert zelf dat er precies één goed antwoord is.
Gebruik:  python3 duif3.py --test 40
"""
import collections, itertools, random, sys
import duif2 as d
from duif2 import emo, cirkel, sneeuw, e, INK, WIT, ROOD, PAPIER, NACHT, SW, SH

CSS3 = f"""
.bord{{position:absolute;inset:0;background:#24453A;display:flex;flex-direction:column;justify-content:center;gap:14px;padding:0 34px}}
.som{{display:flex;align-items:center;gap:14px;height:150px}}
.tg{{position:relative;width:150px;height:150px;background:{WIT};border:5px solid {INK};border-radius:18px;flex:none}}
.op{{font-family:Abril;font-size:84px;line-height:1;color:{WIT};width:52px;text-align:center;flex:none}}
.uitk{{font-family:Abril;font-size:92px;line-height:1;color:#F4C430;margin-left:auto;min-width:150px;text-align:right}}
.uitk.vr{{color:{WIT}}}.uitk.goed{{color:#fff;background:{ROOD};border-radius:16px;padding:6px 18px}}
.som.dim{{opacity:.35}}
.rooster{{position:absolute;left:24px;top:18px;width:704px;height:704px;background:{INK};border-radius:6px}}
.rc{{position:absolute;width:112px;height:112px;background:{WIT}}}.rc.vast{{background:#F3E9D2}}.rc.vul .e{{opacity:.55}}
.rc.vraag{{background:#FBE3E6}}.rc.vraag b{{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;font-family:Abril;font-weight:400;font-size:84px;color:{ROOD}}}
.palet{{position:absolute;right:20px;top:18px;width:220px;background:{INK};border-radius:18px;padding:12px 14px;display:grid;grid-template-columns:1fr;gap:8px}}
.palet .pk{{position:relative;height:104px;background:{WIT};border-radius:12px}}
.palet .pk .letter{{left:14px;top:20px;width:64px;height:64px;font-size:42px}}
.palet .pk.goed{{outline:8px solid {ROOD}}}
.regel{{position:absolute;right:20px;bottom:22px;width:220px;color:{INK};font-family:Plex;font-weight:600;font-size:30px;line-height:1.2;text-transform:uppercase;letter-spacing:.02em}}
.straat{{position:absolute;inset:0;background:#CFE1E6}}
.huizen{{position:absolute;left:0;right:0;top:24px;display:flex;justify-content:space-around}}
.huis{{position:relative;width:200px;height:222px}}
.huis .nr{{position:absolute;left:50%;bottom:-6px;margin-left:-30px;width:60px;height:60px;border-radius:50%;background:{INK};color:{WIT};display:flex;align-items:center;justify-content:center;font-family:Abril;font-size:42px}}
.huis.goed .nr{{background:{ROOD}}}
.tips{{position:absolute;left:22px;right:22px;bottom:20px;top:286px;display:grid;grid-template-columns:1fr 1fr;gap:12px 14px}}
.tip{{position:relative;background:{WIT};border:5px solid {INK};border-radius:16px;display:flex;align-items:center;gap:10px;padding:0 14px 0 64px;font-weight:700;font-size:38px;line-height:1}}
.tip i{{position:absolute;left:12px;top:50%;margin-top:-22px;width:44px;height:44px;border-radius:50%;background:#F4C430;border:3px solid {INK};font-style:normal;font-family:Plex;font-size:30px;display:flex;align-items:center;justify-content:center}}
.tip .ic{{position:relative;width:70px;height:70px;flex:none}}
.plaat{{position:absolute;left:0;top:0;width:{SW}px;height:470px;overflow:hidden}}
.gat{{position:absolute;border:6px dashed {INK};background:{PAPIER};display:flex;align-items:center;justify-content:center;font-family:Abril;font-size:110px;color:{ROOD};z-index:4}}
.gat.goed{{border:8px solid {ROOD};background:transparent;color:transparent}}
.stukken{{position:absolute;left:0;right:0;top:470px;bottom:0;background:#2B3F5C;display:flex;align-items:center;justify-content:center;gap:30px;padding-bottom:10px}}
.stuk{{position:relative;border:6px solid {INK};background:{WIT};box-shadow:8px 8px 0 rgba(0,0,0,.3)}}
.stuk .in{{position:absolute;inset:0;overflow:hidden}}
.stuk .letter{{left:50%;margin-left:-28px;top:auto;bottom:-30px;width:56px;height:56px;font-size:38px}}
.stuk.fout>*{{opacity:.3}}.stuk.goed{{border:10px solid {ROOD}}}.stuk.goed .letter{{background:{ROOD}}}
"""
d.CSS += CSS3


# ------------------------------------------------------------------ 10  REKEN MEE
def _tegel(code, n, opl_dim=False):
    pos = {1: [(70, 70, 104)], 2: [(48, 50, 74), (92, 92, 74)], 3: [(40, 44, 62), (100, 44, 62), (70, 100, 62)], 4: [(42, 42, 58), (98, 42, 58), (42, 98, 58), (98, 98, 58)]}[n]
    return f'<div class="tg">{"".join(emo(code, x, y, s) for x, y, s in pos)}</div>'


def reken(seed, items=("1f384", "1f514", "2b50"), opl=False):
    """Vier sommen. Rij 1-3 verklappen de waarden, rij 4 is de vraag.
    Valkuilen: tegels tonen 1-4 exemplaren (waarde = aantal x stukswaarde) en in rij 4 geldt keer vóór plus.
    Geeft ook de 'naïeve' antwoorden (wie aantallen of volgorde mist) zodat die zeker anders zijn."""
    for extra in range(5000):
        r = random.Random(seed * 1000 + extra)
        A, B, C = items
        va, vb, vc = r.randint(2, 6), r.randint(1, 5), r.randint(2, 4)
        if len({va, vb, vc}) < 3: continue
        na1 = r.choice([2, 3]); na4 = r.choice([n for n in (1, 2, 3, 4) if n != na1])
        nb1 = r.choice([1, 2, 3]); nb4 = r.choice([n for n in (1, 2, 3) if n != nb1])
        nc1 = r.choice([1, 2])
        # rij 1: A+A+A ; rij 2: A + B + B ; rij 3: B + C x C ; rij 4: A + B x C
        r1 = 3 * na1 * va
        r2 = na1 * va + 2 * nb1 * vb
        r3 = nb1 * vb + (nc1 * vc) * (nc1 * vc)
        antw = na4 * va + (nb4 * vb) * (nc1 * vc)
        # naïef 1: aantallen vergeten (elk tegel = waarde uit de vorige rij)
        a1, b1, c1 = r1 // 3, (r2 - r1 // 3) // 2, None
        c1 = round(((r3 - b1)) ** .5) if r3 - b1 > 0 else 0
        naief_aantal = a1 + b1 * c1
        naief_volgorde = (na4 * va + nb4 * vb) * (nc1 * vc)
        if not (12 <= antw <= 99) or antw in (naief_aantal, naief_volgorde) or r1 > 60 or r3 > 80: continue
        break
    rijen = [[(A, na1), "+", (A, na1), "+", (A, na1), r1], [(A, na1), "+", (B, nb1), "+", (B, nb1), r2],
             [(B, nb1), "+", (C, nc1), "×", (C, nc1), r3], [(A, na4), "+", (B, nb4), "×", (C, nc1), "?"]]
    uit = ['<div class="bord">']
    for i, rij in enumerate(rijen):
        cls = "som" + (" dim" if opl and i < 3 else "")
        delen = []
        for x in rij[:5]:
            delen.append(_tegel(*x) if isinstance(x, tuple) else f'<span class="op">{x}</span>')
        u = rij[5]
        if u == "?":
            delen.append(f'<span class="op">=</span><span class="uitk {"goed" if opl else "vr"}">{antw if opl else "?"}</span>')
        else:
            delen.append(f'<span class="op">=</span><span class="uitk">{u}</span>')
        uit.append(f'<div class="{cls}">{"".join(delen)}</div>')
    uit.append("</div>")
    # controle: waarden volgen eenduidig uit rij 1-3 (driehoeksstelsel, positief geheel)
    a = r1 / (3 * na1); b = (r2 - na1 * a) / (2 * nb1); c = ((r3 - nb1 * b) ** .5) / nc1
    uniek = a == va and b == vb and abs(c - vc) < 1e-9
    return "".join(uit), dict(antwoord=antw, waarden=(va, vb, vc), naief=(naief_aantal, naief_volgorde), uniek=uniek,
                              zin=f"{na4}×{va} + ({nb4}×{vb}) × ({nc1}×{vc}) = {antw}")


# ------------------------------------------------------------------ 11  DOOLHOF
def doolhof(seed, kol=13, rij=9, buit="1f4b0", opl=False):
    """Perfect doolhof (één weg tussen elk paar vakjes). Vier ingangen aan de rand. De foute ingangen
    worden afgesloten met één muurtje vlak voor het punt waar hun weg die van de goede raakt:
    je loopt dus lang 'goed' voordat je vastloopt."""
    cel = 62
    ox, oy = (SW - kol * cel) / 2, (SH - rij * cel) / 2
    for extra in range(3000):
        r = random.Random(seed * 1000 + extra)
        open_ = set()
        zien = {(0, 0)}; stapel = [(0, 0)]
        while stapel:
            x, y = stapel[-1]
            nb = [(x + dx, y + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)) if 0 <= x + dx < kol and 0 <= y + dy < rij and (x + dx, y + dy) not in zien]
            if not nb: stapel.pop(); continue
            n = r.choice(nb); open_.add(frozenset(((x, y), n))); zien.add(n); stapel.append(n)
        doel = (kol // 2 + r.choice([-1, 0, 1]), rij // 2 + r.choice([-1, 0, 1]))
        # randvakjes als ingang: onder, links, rechts, boven
        kandidaten = {"onder": [(x, rij - 1) for x in range(1, kol - 1)], "links": [(0, y) for y in range(1, rij - 1)],
                      "rechts": [(kol - 1, y) for y in range(1, rij - 1)], "boven": [(x, 0) for x in range(1, kol - 1)]}
        kanten = r.sample(["onder", "onder", "links", "rechts", "boven"], 4)
        ing = []
        for k in kanten:
            c = r.choice([c for c in kandidaten[k] if all(abs(c[0] - i[0]) + abs(c[1] - i[1]) > 3 for i, _ in ing)] or [None])
            if c is None: break
            ing.append((c, k))
        if len(ing) < 4: continue

        def pad(a, b, muren):
            vorig = {a: None}; q = collections.deque([a])
            while q:
                p = q.popleft()
                if p == b: break
                x, y = p
                for n in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                    if n not in vorig and frozenset((p, n)) in muren:
                        vorig[n] = p; q.append(n)
            if b not in vorig: return None
            w = [b]
            while w[-1] != a: w.append(vorig[w[-1]])
            return w[::-1]
        goed = r.randrange(4)
        gp = pad(ing[goed][0], doel, open_)
        if len(gp) < 26: continue
        gset = set(gp)
        dicht = set(); ok = True
        for i, (c, k) in enumerate(ing):
            if i == goed: continue
            p = pad(c, doel, open_ - dicht)
            if p is None: continue
            # eerste vakje op deze weg dat ook op de goede weg ligt
            j = next(j for j, q in enumerate(p) if q in gset)
            if j < 10: ok = False; break  # te snel vast: te makkelijk
            dicht.add(frozenset((p[j - 1], p[j - 2])) if j >= 2 else frozenset((p[j - 1], p[j])))
        if not ok: continue
        muren_open = open_ - dicht
        bereik = [i for i, (c, k) in enumerate(ing) if pad(c, doel, muren_open)]
        if bereik != [goed]: continue
        gp = pad(ing[goed][0], doel, muren_open)
        break
    else:
        raise RuntimeError("geen doolhof")
    L = []
    hx = lambda x: ox + x * cel; hy = lambda y: oy + y * cel
    for x in range(kol):
        for y in range(rij):
            if x + 1 < kol and frozenset(((x, y), (x + 1, y))) not in muren_open:
                L.append((hx(x + 1), hy(y), hx(x + 1), hy(y + 1)))
            if y + 1 < rij and frozenset(((x, y), (x, y + 1))) not in muren_open:
                L.append((hx(x), hy(y + 1), hx(x + 1), hy(y + 1)))
    ingang = {c: k for c, k in ing}
    for x in range(kol):
        if ingang.get((x, 0)) != "boven": L.append((hx(x), hy(0), hx(x + 1), hy(0)))
        if ingang.get((x, rij - 1)) != "onder": L.append((hx(x), hy(rij), hx(x + 1), hy(rij)))
    for y in range(rij):
        if ingang.get((0, y)) != "links": L.append((hx(0), hy(y), hx(0), hy(y + 1)))
        if ingang.get((kol - 1, y)) != "rechts": L.append((hx(kol), hy(y), hx(kol), hy(y + 1)))
    lijnen = "".join(f'<line x1="{a:.0f}" y1="{b:.0f}" x2="{c:.0f}" y2="{dd:.0f}"/>' for a, b, c, dd in L)
    svg = [f'<svg class="bg" viewBox="0 0 {SW} {SH}"><rect width="{SW}" height="{SH}" fill="#9CC27A"/>',
           f'<rect x="{ox}" y="{oy}" width="{kol * cel}" height="{rij * cel}" fill="#F4EFD8"/>']
    if opl:
        (ex, ey), ek = ing[goed]
        buiten = {"links": (hx(0) - 4, hy(ey) + cel / 2), "rechts": (hx(kol) + 4, hy(ey) + cel / 2), "boven": (hx(ex) + cel / 2, hy(0) - 4), "onder": (hx(ex) + cel / 2, hy(rij) + 4)}[ek]
        pts = f"{buiten[0]:.0f},{buiten[1]:.0f} " + " ".join(f"{hx(x) + cel / 2:.0f},{hy(y) + cel / 2:.0f}" for x, y in gp)
        svg.append(f'<polyline points="{pts}" fill="none" stroke="{ROOD}" stroke-width="20" stroke-linecap="round" stroke-linejoin="round" opacity=".85"/>')
    svg.append(f'<g stroke="#2F5A2A" stroke-width="15" stroke-linecap="round">{lijnen}</g><g stroke="{INK}" stroke-width="5" stroke-linecap="round">{lijnen}</g></svg>')
    uit = ["".join(svg), emo(buit, hx(doel[0]) + cel / 2, hy(doel[1]) + cel / 2, cel * .9)]
    letters = "ABCD"
    volg = sorted(range(4), key=lambda i: ({"links": 0, "boven": 1, "rechts": 2, "onder": 3}[ing[i][1]], ing[i][0]))
    naam = {}
    for n, i in enumerate(volg):
        naam[i] = letters[n]
        (x, y), k = ing[i]
        px, py = {"links": (hx(0) - 36, hy(y) + cel / 2), "rechts": (hx(kol) + 36, hy(y) + cel / 2),
                  "boven": (hx(x) + cel / 2, hy(0) - 34), "onder": (hx(x) + cel / 2, hy(rij) + 34)}[k]
        kleur = ROOD if (opl and i == goed) else INK
        dim = ' style="opacity:.35"' if (opl and i != goed) else ""
        stijl = f"left:{px - 31:.0f}px;top:{py - 31:.0f}px;" + (f"background:{ROOD}" if opl and i == goed else ("opacity:.35" if opl else ""))
        uit.append(f'<div class="letter" style="{stijl}">{letters[n]}</div>')
    return "".join(uit), dict(antwoord=naam[goed], weglengte=len(gp), uniek=True, ingangen=4, zin=f"via ingang {naam[goed]}")


# ------------------------------------------------------------------ 12  KERSTSUDOKU
SUDO_STD = ["1f384", "2b50", "1f514", "1f381", "26c4", "1f56f"]


def _oplossingen(g, max_n=2):
    """Telt oplossingen van een 6x6-sudoku (blokken 2 rijen x 3 kolommen), tot max_n."""
    g = list(g); n = [0]
    def kan(i, v):
        rr, cc = divmod(i, 6)
        if any(g[rr * 6 + k] == v for k in range(6)): return False
        if any(g[k * 6 + cc] == v for k in range(6)): return False
        br, bc = rr // 2 * 2, cc // 3 * 3
        return not any(g[(br + a) * 6 + bc + b] == v for a in range(2) for b in range(3))
    def zoek():
        if n[0] >= max_n: return
        leeg = [i for i in range(36) if g[i] is None]
        if not leeg: n[0] += 1; return
        best = min(leeg, key=lambda i: sum(kan(i, v) for v in range(6)))
        for v in range(6):
            if kan(best, v):
                g[best] = v; zoek(); g[best] = None
    zoek()
    return n[0]


def _kandidaten(g, i):
    rr, cc = divmod(i, 6); br, bc = rr // 2 * 2, cc // 3 * 3
    weg = {g[rr * 6 + k] for k in range(6)} | {g[k * 6 + cc] for k in range(6)} | {g[(br + a) * 6 + bc + b] for a in range(2) for b in range(3)}
    return [v for v in range(6) if v not in weg]


def sudoku(seed, opl=False, max_vast=13, min_kand=3, items=None):
    SUDO = list(items or SUDO_STD)
    """6x6 met plaatjes. Minimaal aantal gegeven vakjes waarbij de oplossing uniek blijft.
    Het vraagteken staat op een vakje waar na simpel wegstrepen nog minstens 3 kandidaten over zijn."""
    for extra in range(400):
        r = random.Random(seed * 1000 + extra)
        basis = [[(c + 3 * (rr % 2) + rr // 2) % 6 for c in range(6)] for rr in range(6)]
        # schud: cijfers, rijen binnen bandjes, bandjes, kolommen binnen stapels, stapels
        perm = r.sample(range(6), 6)
        rijen = [b * 2 + i for b in r.sample(range(3), 3) for i in r.sample(range(2), 2)]
        kols = [s * 3 + i for s in r.sample(range(2), 2) for i in r.sample(range(3), 3)]
        vol = [perm[basis[rr][cc]] for rr in rijen for cc in kols]
        if _oplossingen(vol, 1) != 1: continue
        g = list(vol)
        for i in r.sample(range(36), 36):
            v = g[i]; g[i] = None
            if _oplossingen(g) != 1: g[i] = v
        if sum(x is not None for x in g) > max_vast: continue
        leeg = [i for i in range(36) if g[i] is None and len(_kandidaten(g, i)) >= min_kand]
        if not leeg: continue
        vraag = r.choice(leeg)
        break
    else:
        raise RuntimeError("geen sudoku")
    letters = "ABCDEF"
    cellen = []
    pos = lambda rr, cc: (8 + cc * 114 + (cc >= 3) * 6, 8 + rr * 114 + (rr >= 2) * 6 + (rr >= 4) * 6)
    for i in range(36):
        rr, cc = divmod(i, 6)
        x, y = pos(rr, cc)
        st = f'style="left:{x}px;top:{y}px"'
        if g[i] is not None:
            cellen.append(f'<div class="rc vast" {st}>{emo(SUDO[g[i]], 56, 56, 84)}</div>')
        elif i == vraag:
            cellen.append(f'<div class="rc vraag" {st}>' + (emo(SUDO[vol[i]], 56, 56, 84) if opl else "<b>?</b>") + "</div>")
        elif opl:
            cellen.append(f'<div class="rc vul" {st}>{emo(SUDO[vol[i]], 56, 56, 70, ink=0)}</div>')
        else:
            cellen.append(f'<div class="rc" {st}></div>')
    pal = "".join(f'<div class="pk{" goed" if opl and k == vol[vraag] else ""}">{emo(SUDO[k], 134, 52, 84)}<b class="letter">{letters[k]}</b></div>' for k in range(6))
    rr, cc = divmod(vraag, 6)
    x, y = pos(rr, cc)
    extra_c = cirkel(24 + x + 56, 18 + y + 56, 70) if opl else ""
    htmlx = (f'<svg class="bg" viewBox="0 0 {SW} {SH}"><rect width="{SW}" height="{SH}" fill="#D9C9A6"/></svg>'
             f'<div class="rooster">{"".join(cellen)}</div><div class="palet">{pal}</div>'
             f'{extra_c}')
    return htmlx, dict(antwoord=letters[vol[vraag]], vast=sum(x is not None for x in g), kandidaten_vraag=len(_kandidaten(g, vraag)),
                       uniek=_oplossingen(g) == 1, vraag=(rr + 1, cc + 1), symbool=SUDO[vol[vraag]])


# ------------------------------------------------------------------ 13  WIE WOONT WAAR?
DEUR = ["#C8102E", "#2E6FB5", "#2E8B57", "#F4C430"]


def _huis(deur, inhoud=""):
    return (f'<svg viewBox="0 0 200 222" style="position:absolute;inset:0"><g stroke="{INK}" stroke-width="6" stroke-linejoin="round">'
            f'<path d="M16 96 L100 18 L184 96 Z" fill="#8A5A3C"/><rect x="30" y="96" width="140" height="100" fill="#F7F4EE"/>'
            f'<rect x="78" y="124" width="44" height="72" fill="{deur}"/><rect x="40" y="112" width="30" height="30" fill="#CFE1E6"/>'
            f'<rect x="130" y="112" width="30" height="30" fill="#CFE1E6"/></g></svg>{inhoud}')


def wiewoont(seed, dieren=("1f98a", "1f43b", "1f431", "1f989"), dingen=("1f4b0", "1f6f7", "1f9e3", "1f3ee"), opl=False, min_tips=6):
    """Vier huizen op een rij, vier dieren, vier spullen. Beeldaanwijzingen. Vraag: in welk huis ligt de buit
    (spullen[0])? Alleen precies één indeling past, en elke aanwijzing is nodig."""
    N = 4
    alle = [(p, q) for p in itertools.permutations(range(N)) for q in itertools.permutations(range(N))]  # p[dier]=huis, q[ding]=huis
    for extra in range(3000):
        r = random.Random(seed * 1000 + extra)
        P = tuple(r.sample(range(N), N)); Q = tuple(r.sample(range(N), N))
        pool = []
        for a, b in itertools.permutations(range(N), 2):
            pool.append((("naast", a, b), lambda p, q, a=a, b=b: abs(p[a] - p[b]) == 1))
            pool.append((("links", a, b), lambda p, q, a=a, b=b: p[a] < p[b]))
            pool.append((("nietnaast", a, b), lambda p, q, a=a, b=b: abs(p[a] - p[b]) > 1))
        for a in range(N):
            pool.append((("rand", a), lambda p, q, a=a: p[a] in (0, N - 1)))
            pool.append((("nietrand", a), lambda p, q, a=a: p[a] not in (0, N - 1)))
            for k in range(N):
                pool.append((("heeft", a, k), lambda p, q, a=a, k=k: p[a] == q[k]))
                pool.append((("heeftniet", a, k), lambda p, q, a=a, k=k: p[a] != q[k]))
                pool.append((("dingnaast", k, a), lambda p, q, a=a, k=k: abs(q[k] - p[a]) == 1))
            pool.append((("deur", a, P[a]), lambda p, q, a=a: True))
        for k in range(N):
            pool.append((("dingrand", k), lambda p, q, k=k: q[k] in (0, N - 1)))
        pool = [(t, f) for t, f in pool if t[0] != "deur" and f(P, Q)]
        # deur-aanwijzing (dier achter een kleur) is te sterk; laat hem weg
        r.shuffle(pool)
        # 'heeft' en 'rand' zijn sterk: liever zwakke aanwijzingen eerst
        zwak = {"naast": 1, "links": 1, "nietnaast": 1, "nietrand": 2, "rand": 2, "heeftniet": 1, "dingnaast": 1, "dingrand": 2, "heeft": 3}
        pool.sort(key=lambda t: zwak[t[0][0]] + r.random() * 1.5)
        gekozen = []; over = alle
        for t, f in pool:
            nieuw = [s for s in over if f(*s)]
            if len(nieuw) < len(over):
                gekozen.append((t, f)); over = nieuw
            if len(over) == 1: break
        if len(over) != 1: continue
        # minimaal maken
        changed = True
        while changed:
            changed = False
            for i in range(len(gekozen)):
                rest = gekozen[:i] + gekozen[i + 1:]
                if sum(1 for s in alle if all(f(*s) for _, f in rest)) == 1:
                    gekozen = rest; changed = True; break
        if not (min_tips <= len(gekozen) <= 6): continue
        if sum(1 for t, _ in gekozen if t[0] == "heeft") > 1: continue
        if any(t[0] == "heeft" and t[2] == 0 for t, _ in gekozen): continue  # buit niet direct verklappen
        break
    else:
        raise RuntimeError("geen indeling")
    huis_buit = Q[0]
    # tekenen
    huizen = []
    for h in range(N):
        a = P.index(h); k = Q.index(h)
        inhoud = ""
        if opl:
            inhoud = emo(dieren[a], 100, 160, 92) + emo(dingen[k], 168, 56, 68)
        cls = "huis" + (" goed" if opl and h == huis_buit else "")
        huizen.append(f'<div class="{cls}">{_huis(DEUR[h], inhoud)}<div class="nr">{h + 1}</div></div>')
    def ic(c): return f'<span class="ic">{emo(c, 35, 35, 64)}</span>'
    tips = []
    for n, (t, _) in enumerate(gekozen, 1):
        s = t[0]
        if s == "naast": inh = ic(dieren[t[1]]) + "woont naast" + ic(dieren[t[2]])
        elif s == "nietnaast": inh = ic(dieren[t[1]]) + "niet naast" + ic(dieren[t[2]])
        elif s == "links": inh = ic(dieren[t[1]]) + "links van" + ic(dieren[t[2]])
        elif s == "rand": inh = ic(dieren[t[1]]) + "woont aan de rand"
        elif s == "nietrand": inh = ic(dieren[t[1]]) + "niet aan de rand"
        elif s == "heeft": inh = ic(dieren[t[1]]) + "heeft" + ic(dingen[t[2]])
        elif s == "heeftniet": inh = ic(dieren[t[1]]) + "heeft geen" + ic(dingen[t[2]])
        elif s == "dingnaast": inh = ic(dingen[t[1]]) + "ligt naast" + ic(dieren[t[2]])
        elif s == "dingrand": inh = ic(dingen[t[1]]) + "ligt aan de rand"
        tips.append(f'<div class="tip"><i>{n}</i>{inh}</div>')
    htmlx = (f'<div class="straat"></div><svg class="bg" viewBox="0 0 {SW} {SH}"><rect y="246" width="{SW}" height="{SH - 246}" fill="#D9C9A6"/>'
             f'<path d="M0 246 H{SW}" stroke="{INK}" stroke-width="5"/></svg><div class="huizen">{"".join(huizen)}</div><div class="tips">{"".join(tips)}</div>')
    return htmlx, dict(antwoord=str(huis_buit + 1), aanwijzingen=len(gekozen), uniek=True, elke_aanwijzing_nodig=True,
                       soorten=[t[0] for t, _ in gekozen], indeling=dict(dieren=P, dingen=Q))


# ------------------------------------------------------------------ 14  WELK STUKJE PAST?
def stukje(seed, opl=False, decor=None, wissel=None, held=None, achter="#E4EEF0"):
    """Drukke plaat met een gat. Vier stukjes: het goede, het goede gespiegeld, een stukje dat een halve
    figuur verschoven is, en het goede met één figuur verwisseld. Alleen het goede sluit overal aan."""
    W, H = SW, 470
    r = random.Random(seed)
    decor = decor or ["1f384", "1f332", "1f3e0", "1f3e1", "26c4", "1f381", "1f514", "2b50", "1f98c", "1f415", "1f408", "1f427", "1f3ee", "1f6f7", "1f9e3", "1f36a"]
    for extra in range(500):
        r = random.Random(seed * 1000 + extra)
        dingen = []
        for _ in range(60):
            for _try in range(30):
                s = r.uniform(62, 104); x = r.uniform(30, W - 30); y = r.uniform(40, H - 20)
                if all(((x - a) ** 2 + (y - b) ** 2) ** .5 > (s + t) * .42 for a, b, t, _, _ in dingen):
                    dingen.append((x, y, s, r.choice(decor), r.random() < .5)); break
        G = 210
        gx, gy = r.uniform(80, W - G - 80), r.uniform(40, H - G - 30)
        binnen = [i for i, (x, y, s, c, f) in enumerate(dingen) if gx + 25 < x < gx + G - 25 and gy + 25 < y < gy + G - 25]
        rand = [i for i, (x, y, s, c, f) in enumerate(dingen) if (gx - s / 2 < x < gx + G + s / 2 and gy - s / 2 < y < gy + G + s / 2) and i not in binnen]
        if held:
            hx_, hy_ = gx + G * r.uniform(.4, .6), gy + G * r.uniform(.45, .6)
            dingen = [t for t in dingen if ((t[0] - hx_) ** 2 + (t[1] - hy_) ** 2) ** .5 > (t[2] + 110) * .45]
            dingen.append((hx_, hy_, 110, held, r.random() < .5))
            binnen = [i for i, (x, y, s, c, f) in enumerate(dingen) if gx + 25 < x < gx + G - 25 and gy + 25 < y < gy + G - 25]
            rand = [i for i, (x, y, s, c, f) in enumerate(dingen) if (gx - s / 2 < x < gx + G + s / 2 and gy - s / 2 < y < gy + G + s / 2) and i not in binnen]
        # het verwisselde figuur moet zichtbaar buiten het gat steken, anders past het wisselstukje ook
        # (.30 breed en .22 hoog: ook smalle bomen en platte auto's steken dan echt uit) en niet bedekt worden
        def uitsteek(i):
            x, y, m = dingen[i][:3]
            if any(((x - a) ** 2 + (y - b) ** 2) ** .5 < (m + n) * .5 for a, b, n, _, _ in dingen[i + 1:]): return 0
            return max(gx - x + m * .30, x + m * .30 - gx - G, gy - y + m * .22, y + m * .22 - gy - G)
        steekt = [i for i, (x, y, m, c, f) in enumerate(dingen) if c != held and gx + 6 < x < gx + G - 6 and gy + 6 < y < gy + G - 6 and uitsteek(i) >= 12]
        if len(binnen) < 3 or len(rand) < 4 or not steekt: continue
        break
    else:
        raise RuntimeError("geen stukje")
    wissel_i = r.choice(steekt)
    oud = dingen[wissel_i][3]
    nieuw = wissel or r.choice([c for c in decor if c != oud and c != held and c not in [dingen[i][3] for i in binnen]])
    dx, dy = r.choice([(46, 0), (-46, 0), (0, 46), (0, -46), (36, 36)])

    def laag(lijst, ox=0, oy=0):
        return "".join(emo(c, x - ox, y - oy, s, flip=f) for x, y, s, c, f in lijst)
    plaat_bg = f'<svg class="bg" viewBox="0 0 {W} {H}" style="height:{H}px"><rect width="{W}" height="{H}" fill="{achter}"/></svg>'
    gat = f'<div class="gat{" goed" if opl else ""}" style="left:{gx:.0f}px;top:{gy:.0f}px;width:{G}px;height:{G}px">?</div>'
    plaat = f'<div class="plaat">{plaat_bg}{laag(dingen)}{gat}</div>'
    S = 196 / G  # stukjes op 196 px
    def stuk(lijst, ox, oy, spiegel=False):
        # spiegelen rond hetzelfde vlak als de andere stukjes, anders verraadt een lege rand het foute stukje
        t = (f"transform:translateX(196px) scale({-S:.4f},{S:.4f})" if spiegel else f"transform:scale({S:.4f})") + ";transform-origin:0 0;"
        inner = f'<div style="position:absolute;left:0;top:0;width:{G}px;height:{G}px;{t}"><svg class="bg" viewBox="0 0 {G} {G}"><rect width="{G}" height="{G}" fill="{achter}"/></svg>{laag(lijst, ox, oy)}</div>'
        return inner
    gewisseld = [(x, y, s, (nieuw if i == wissel_i else c), f) for i, (x, y, s, c, f) in enumerate(dingen)]
    varianten = [("goed", stuk(dingen, gx, gy)), ("spiegel", stuk(dingen, gx, gy, True)),
                 ("schuif", stuk(dingen, gx + dx, gy + dy)), ("wissel", stuk(gewisseld, gx, gy))]
    r.shuffle(varianten)
    kaarten = []
    for i, (soort, inner) in enumerate(varianten):
        cls = "stuk" + ((" goed" if soort == "goed" else " fout") if opl else "")
        kaarten.append(f'<div class="{cls}" style="width:208px;height:208px"><div class="in" style="transform:scale({196 / 196})">{inner}</div><b class="letter">{"ABCD"[i]}</b></div>')
    htmlx = plaat + f'<div class="stukken">{"".join(kaarten)}</div>'
    goed = [i for i, (s, _) in enumerate(varianten) if s == "goed"][0]
    return htmlx, dict(antwoord="ABCD"[goed], in_gat=len(binnen), aan_rand=len(rand), verschuiving=(dx, dy), wissel=(oud, nieuw),
                       uniek=len(binnen) >= 3 and nieuw != oud and (dx, dy) != (0, 0),
                       soorten={"ABCD"[i]: s for i, (s, _) in enumerate(varianten)})


# ------------------------------------------------------------------ 15  VERSCHILLEN (zwaar)
def verschillen(seed, scene, bg, wissel, spiegel=(), vast=None, aantal=7, opl=False, labels=("gisteren", "vandaag")):
    """Twee keer dezelfde plaat van 984x362 met precies `aantal` verschillen, elk op een ander voorwerp.
    scene: [(naam, code, x, voet, maat, flip)], achterste eerst. wissel: {naam: andere code}.
    spiegel: namen die gespiegeld mogen worden (alleen duidelijk scheve tekeningen). vast: {naam: "weg"|"wissel"|"spiegel"}.
    De rest wordt gekozen uit weg/erbij (= weg in het eerste paneel), wissel en spiegel, zo gelijk mogelijk verdeeld."""
    r = random.Random(seed)
    Hh = (SH - 16) // 2
    wijzig = dict(vast or {})
    namen = [n for n, *_ in scene if n not in wijzig]
    soorten = ["wissel", "spiegel", "weg", "erbij"]
    n = 0
    while len(wijzig) < aantal:
        soort = soorten[n % 4]; n += 1
        kan = [k for k in namen if k not in wijzig and (soort != "wissel" or k in wissel) and (soort != "spiegel" or k in spiegel)]
        if kan: wijzig[r.choice(kan)] = soort
    lagen, plekken = ([], []), []
    for naam, c, x, voet, s, flip in scene:
        w = wijzig.get(naam)
        for nr in (0, 1):
            if (w == "weg" and nr == 1) or (w == "erbij" and nr == 0): continue
            lagen[nr].append(emo(wissel[naam] if (w == "wissel" and nr == 1) else c, x, voet - s / 2, s, flip=(not flip if (w == "spiegel" and nr == 1) else flip)))
        if w: plekken.append((x, voet - s / 2, max(34, s * .58)))
    cirkels = "".join(cirkel(x, y, rr, dik=7) for x, y, rr in plekken) if opl else ""
    paneel = lambda inhoud, label: f'<div class="paneel" style="height:{Hh}px"><span class="chip">{label}</span>{bg}{inhoud}</div>'
    # controle: zelfde aantal, elk op een eigen voorwerp, wissel is echt een andere tekening
    ok = len(wijzig) == aantal and all(wissel[k] != dict((a, b) for a, b, *_ in scene)[k] for k, v in wijzig.items() if v == "wissel")
    return (f'<div class="tweeluik">{paneel("".join(lagen[0]), labels[0])}{paneel("".join(lagen[1]) + cirkels, labels[1])}</div>',
            dict(verschillen=len(wijzig), uniek=ok, soorten=wijzig))


# ------------------------------------------------------------------ 16  KUBUS
VLAK = [("#E0453A", '<circle cx="50" cy="50" r="24"/>'), ("#3E7CC4", '<path d="M50 20V80M20 50H80" stroke-width="17"/>'),
        ("#F4C430", '<rect x="27" y="27" width="46" height="46"/>'), ("#3F9E63", '<rect x="28" y="28" width="44" height="44" fill="none" stroke-width="12"/>'),
        ("#FFFFFF", '<circle cx="50" cy="50" r="21" fill="none" stroke-width="13"/>'),
        ("#EE8A2F", '<circle cx="31" cy="31" r="10"/><circle cx="69" cy="31" r="10"/><circle cx="31" cy="69" r="10"/><circle cx="69" cy="69" r="10"/>')]
# bouwplaten (rij, kolom); alleen vormen die niet op het bekende kruis lijken
PLATEN = [[(0, 0), (0, 1), (1, 1), (1, 2), (2, 2), (2, 3)], [(0, 0), (0, 1), (0, 2), (1, 2), (1, 3), (1, 4)],
          [(0, 0), (1, 0), (1, 1), (1, 2), (2, 2), (2, 3)], [(0, 1), (1, 0), (1, 1), (1, 2), (2, 2), (2, 3)]]


def _vlak(n):
    """Tekens zijn een kwartslag draaibaar zonder te veranderen: hoe een teken gedraaid staat doet er dus nooit toe."""
    kleur, teken = VLAK[n]
    return f'<rect width="100" height="100" fill="{kleur}" stroke="{INK}" stroke-width="5"/><g fill="{INK}" stroke="{INK}" stroke-width="0">{teken}</g>'


def _vouw(plaat):
    """Vouwt de bouwplaat (buitenkant naar je toe) en geeft per vakje de richting waarin dat vlak wijst."""
    min_ = lambda v: tuple(-x for x in v)
    stand = {plaat[0]: ((0, 0, 1), (1, 0, 0), (0, -1, 0))}; rij = [plaat[0]]  # normaal, rechts, omlaag
    while rij:
        c = rij.pop(); n, r, o = stand[c]
        for (dy, dx), nieuw in (((0, 1), (r, min_(n), o)), ((0, -1), (min_(r), n, o)), ((1, 0), (o, r, min_(n))), ((-1, 0), (min_(o), r, n))):
            b = (c[0] + dy, c[1] + dx)
            if b in plaat and b not in stand: stand[b] = nieuw; rij.append(b)
    return [stand[c][0] for c in plaat]


def kubus(seed, opl=False, held="1f916"):
    """Eén bouwplaat, zes kubussen (boven, links, rechts zichtbaar). Precies één kan kloppen: drie foute zijn het
    spiegelbeeld van een echte hoek, twee tonen vlakken die op de kubus tegenover elkaar liggen."""
    r = random.Random(seed)
    plaat = r.choice(PLATEN)
    plaat = [(k, rr) for rr, k in plaat]  # rechtop, past naast de kubussen; kantelen = spiegelen, dus gewoon een andere geldige plaat
    normaal = _vouw(plaat); assert len(set(normaal)) == 6
    tekens = r.sample(range(6), 6)  # tekens[i] = vlak op vakje i
    N = {tekens[i]: normaal[i] for i in range(6)}
    def det(a, b, c): return a[0] * (b[1] * c[2] - b[2] * c[1]) - a[1] * (b[0] * c[2] - b[2] * c[0]) + a[2] * (b[0] * c[1] - b[1] * c[0])
    # boven, rechts, links lopen met de klok mee rond de zichtbare hoek
    soort = {t: ("goed" if (q := det(*(N[x] for x in t))) == -1 else "spiegel" if q == 1 else "tegenover") for t in itertools.permutations(range(6), 3)}
    def trek(s, n, bezet):
        uit = []
        kan = [t for t in soort if soort[t] == s]; r.shuffle(kan)
        for t in kan:
            if frozenset(t) not in bezet: uit.append(t); bezet.add(frozenset(t))
            if len(uit) == n: return uit
        raise RuntimeError("te weinig hoeken")
    bezet = set()
    opties = trek("goed", 1, bezet) + trek("spiegel", 3, bezet) + trek("tegenover", 2, bezet)
    r.shuffle(opties)
    goed = [i for i, t in enumerate(opties) if soort[t] == "goed"]
    zicht = set(opties[goed[0]])
    mh = max(y for y, _ in plaat) + 1; mw = max(x for _, x in plaat) + 1
    c = min(100, 300 / mw, 440 / mh)
    ox, oy = 172 - mw * c / 2, 24
    net = "".join(f'<g transform="translate({ox + x * c:.1f} {oy + y * c:.1f}) scale({c / 100:.3f})"{" opacity=" + chr(34) + ".3" + chr(34) if opl and tekens[i] not in zicht else ""}>{_vlak(tekens[i])}</g>' for i, (y, x) in enumerate(plaat))
    if opl:
        net += "".join(f'<rect x="{ox + x * c:.1f}" y="{oy + y * c:.1f}" width="{c:.1f}" height="{c:.1f}" fill="none" stroke="{ROOD}" stroke-width="10"/>' for i, (y, x) in enumerate(plaat) if tekens[i] in zicht)
    a, h = 82, 47  # halve breedte en halve hoogte van het bovenvlak
    kaarten = []
    for i, (boven, rechts, links) in enumerate(opties):
        m = lambda n, x0, y0, ux, uy, vx, vy: f'<g transform="matrix({ux / 100} {uy / 100} {vx / 100} {vy / 100} {x0} {y0})">{_vlak(n)}</g>'
        z = 95
        k = (m(boven, 100, 14, a, h, -a, h) + m(links, 100 - a, 14 + h, a, h, 0, z) + m(rechts, 100, 14 + 2 * h, a, -h, 0, z))
        cls = "schim" + ((" goed" if i in goed else " fout") if opl else "")
        kaarten.append(f'<div class="{cls}" style="width:200px;height:266px"><svg viewBox="0 0 200 216" style="position:absolute;left:0;top:4px;width:100%"><g stroke-linejoin="round">{k}</g></svg><b class="letter">{"ABCDEF"[i]}</b></div>')
    bg = f'<svg class="bg" viewBox="0 0 {SW} {SH}"><rect width="{SW}" height="{SH}" fill="#CFE1E6"/><rect y="650" width="{SW}" height="90" fill="#9DB9C2" stroke="{INK}" stroke-width="4"/>{net}</svg>'
    robot = emo(held, 172, 610, 210) if held else ""
    rooster = f'<div style="position:absolute;right:16px;top:32px;width:628px;display:grid;grid-template-columns:repeat(3,200px);gap:76px 14px">{"".join(kaarten)}</div>'
    return bg + robot + rooster, dict(antwoord="ABCDEF"[goed[0]], uniek=len(goed) == 1, soorten={"ABCDEF"[i]: soort[t] for i, t in enumerate(opties)})


# ------------------------------------------------------------------ 17  KRAAK DE CODE ZONDER SLEUTEL
def beeldcode(seed, woord="GEDICHT", beelden=(("1f415", "HOND"), ("1f410", "GEIT"), ("1f381", "CADEAU")), kop="Sorry!", sub="erbij zat een",
              symbolen=("1f384", "2b50", "1f514", "2744", "1f56f", "1f36a", "1f98c", "26c4", "1f9e6", "1f36d", "1f511", "1f9e3"), opl=False):
    """Kraak de code zonder sleutel: drie plaatjes met hun naam in symbolen. Raad de namen, dan ken je de letters."""
    r = random.Random(seed)
    letters = sorted(set("".join(w for _, w in beelden)))
    sleutel = dict(zip(letters, r.sample(list(symbolen), len(letters))))
    tegel = lambda c, s: (f'<div style="position:relative;width:{s}px;height:{s}px;background:{PAPIER};border:4px solid {INK};border-radius:12px;flex:none">'
                          + (f'<b style="position:absolute;inset:0;display:flex;align-items:center;justify-content:center;font-family:Abril;font-weight:400;font-size:{s * .76:.0f}px;color:{ROOD}">{c}</b>' if opl else emo(sleutel[c], s / 2 - 4, s / 2 - 4, s * .72)) + '</div>')
    rijen = "".join(f'<div style="display:flex;align-items:center;gap:12px;height:112px"><div style="position:relative;width:112px;height:108px;flex:none">{emo(b, 56, 54, 98)}</div><span style="font-family:Abril;font-size:60px;color:{WIT};width:44px">=</span>{"".join(tegel(c, 96) for c in w)}</div>' for b, w in beelden)
    htmlx = (f'<div style="height:100%;background:#2F5D50;padding:22px 0 0"><div style="width:900px;height:318px;margin:0 auto;background:{WIT};border:6px solid {INK};transform:rotate(-1deg);box-shadow:12px 12px 0 rgba(0,0,0,.28);text-align:center;padding-top:16px">'
             f'<p class="groet">{e(kop)}</p><p class="van" style="margin:8px 0 14px">{e(sub)}</p><div style="display:flex;gap:9px;justify-content:center">{"".join(tegel(c, 112) for c in woord)}</div></div>'
             f'<div style="margin:24px 0 0 98px;display:flex;flex-direction:column;gap:6px">{rijen}</div></div>')
    terug = {v: k for k, v in sleutel.items()}
    ok = set(woord) <= set(letters) and len(terug) == len(letters) and "".join(terug[sleutel[c]] for c in woord) == woord
    # elk plaatje is nodig: zonder dat plaatje mis je minstens één letter van het antwoord
    nodig = all(set(woord) - set("".join(w for j, (_, w) in enumerate(beelden) if j != i)) for i in range(len(beelden)))
    return htmlx, dict(antwoord=woord, uniek=ok, elk_plaatje_nodig=nodig, symbolen=len(letters))


def test(n):
    T = collections.OrderedDict()
    T["Reken mee"] = lambda s: reken(s)[1]
    T["Doolhof"] = lambda s: doolhof(s)[1]
    T["Kerstsudoku"] = lambda s: sudoku(s)[1]
    T["Wie woont waar?"] = lambda s: wiewoont(s)[1]
    T["Welk stukje?"] = lambda s: stukje(s)[1]
    T["Kubus"] = lambda s: kubus(s)[1]
    T["Beeldcode"] = lambda s: beeldcode(s)[1]
    for naam, f in T.items():
        goed, ant = 0, collections.Counter()
        for s in range(1, n + 1):
            try:
                i = f(s)
            except Exception as ex:
                print("  FOUT", naam, s, ex); continue
            goed += bool(i.get("uniek")); ant[str(i.get("antwoord"))] += 1
        print(f"{naam:16s} {goed}/{n} geldig, antwoorden {dict(ant)}")


if __name__ == "__main__":
    if sys.argv[1] == "--test":
        test(int(sys.argv[2]))
