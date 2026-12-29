#!/usr/bin/env python3
"""Maakt van één uitgewerkte versie een Reel: 1080x1920, 30 beelden per seconde, met eigen geluid.

Gebruik vanuit de repo-root:
  python3 .claude/skills/dagkrant/scripts/reel.py kandidaten/011 c              maakt reels/011-c/
  python3 .claude/skills/dagkrant/scripts/reel.py kandidaten/011 c --stil       alleen de beelden om te keuren (snel)
  python3 .claude/skills/dagkrant/scripts/reel.py kandidaten/011 --alle --stil  alle versies van die avond

Opties: --tellen 15 (aftellen in seconden), --haak "korte vraag" (kop in plaats van de vraag van de versie),
        --nieuws "één zin" (in plaats van de eerste zin van het bericht), --uit map, --zonder-oplossing (antwoord in de reacties).

Opbouw: vraag met aftelklok, de oplossing schuift in beeld, de oplossing, en dan "Echt gebeurd." met de doorstuurvraag
en het volgblok. Ooggetuige begint met vijf tellen kijken. In de map komen reel.mp4, omslag.jpg, caption.txt, reactie.txt,
reel.json (instellingen en keuring), keurblad.jpg (vijf beelden naast elkaar) en keur/ met die beelden los (niet in git).

Indeling van het beeld: het papier loopt van rand tot rand (geen donkere strook). Alles wat telt, ook de krantenkop,
staat tussen y=292 en y=1620, en het speelveld is 890 breed. Dan valt er niets weg in de uitsnede voor de feed (4:5,
y=285 tot 1635) en het profiel (3:4, y=240 tot 1680). Boven die zone zet Instagram zelf de accountnaam neer, eronder
de naam, het bijschrift en het geluid, en rechts de knoppen. Daar staat dus alleen papier, met onderin een spoor van
duivenpootjes als versiering: geen tekst, want die zou door de tekst van Instagram heen lopen."""
import argparse, importlib.util, json, math, pathlib, re, shutil, struct, subprocess, sys, tempfile, wave

HIER = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HIER))
import duif2 as d
import duif3, duif4  # noqa: laden hun CSS

W, H, FPS = 1080, 1920, 30
MY = 292                                   # bovenkant van de krantenkop: onder de accountnaam die Instagram in de feed toont
KX, KB, KY, KH = 95, 890, 407, 1213        # kolom met de inhoud: links, breedte, boven, hoogte (loopt tot y=1620)
SCH = (KB - 12) / d.SW                     # het speelveld van 984 breed past zo in de kolom
VH = round(d.SH * SCH)                     # hoogte van het speelveld in beeld
ONDER = KY + KH                            # tot hier de inhoud; daaronder zet Instagram zijn eigen tekst
ROOD, INK, WIT = (200, 16, 46), (26, 26, 26), (247, 244, 238)
STERKNAAM = d.STERKNAAM

# Hoe lang het aftellen duurt per soort (uit duif2.TELLEN). None = niet geschikt voor een Reel: te veel lezen of rekenen
# voor een telefoon. ZOEKWOORD = het woord waarop mensen zo'n puzzel zoeken; komt vooraan in het bijschrift en als hashtag.
REELTIJD = {t: (n if n <= 20 else None) for t, n in d.TELLEN.items()}
ZOEKWOORD = d.ZOEKWOORD
KIJKTIJD = 5                               # Ooggetuige: zo lang staat het bewakingsbeeld er
T_WIS, T_MENG, T_OPL, T_ECHT, T_KNIP = 1.3, 0.25, 3.0, 6.5, 0.35

KLOK = (f'<svg viewBox="0 0 40 44" width="40" height="44"><rect x="15" y="0" width="10" height="6" rx="2" fill="{d.WIT}"/>'
        f'<circle cx="20" cy="25" r="16" fill="none" stroke="{d.WIT}" stroke-width="5"/>'
        f'<path d="M20 25 V14 M20 25 L28 29" stroke="{d.WIT}" stroke-width="5" stroke-linecap="round" fill="none"/></svg>')

RCSS = f"""
html,body{{margin:0;width:{W}px;height:{H}px;overflow:hidden}}
.reel{{position:relative;width:{W}px;height:{H}px;background:{d.PAPIER};color:{d.INK};font-family:Serif4,Georgia,serif;overflow:hidden}}
.rspoor{{position:absolute;left:0;top:0;width:{W}px;height:{H}px}}
.rmast{{position:absolute;left:{KX}px;width:{KB}px;top:{MY}px;margin:0}}
.kolom{{position:absolute;left:{KX}px;width:{KB}px;top:{KY}px;height:{KH}px;display:flex;flex-direction:column}}
.rkopvak{{height:170px;margin:12px -53px 0;display:flex;align-items:center;justify-content:center;flex:none}}
.rkop{{margin:0;width:100%;font-family:Abril;font-weight:400;font-size:104px;line-height:.98;text-align:center;text-wrap:balance}}
.rkop.rood{{color:{d.ROOD}}}
.rmid{{display:flex;justify-content:center;margin-top:12px;flex:none}}
.rpil{{display:inline-flex;align-items:center;gap:14px;height:58px;background:{d.ROOD};color:{d.WIT};font-family:Plex;font-weight:600;font-size:34px;letter-spacing:.04em;text-transform:uppercase;padding:0 22px 0 16px;border-radius:12px;white-space:nowrap}}
.rpil.ink{{background:{d.INK};padding:0 22px}}
.rveld{{margin-top:14px;width:{KB}px;height:{VH + 12}px;border:6px solid {d.INK};background:{d.WIT};overflow:hidden;flex:none}}
.rveld .scene{{transform:scale({SCH:.5f});transform-origin:0 0}}
.rbalk{{display:flex;align-items:center;gap:14px;height:56px;margin-top:12px;flex:none}}
#tel{{width:92px;height:56px;flex:none}}
#spoor{{flex:1;height:36px;border:5px solid {d.INK};background:{d.WIT};border-radius:10px}}
.rbalk p{{margin:0;flex:1;text-align:center;font-family:Plex;font-weight:600;font-size:32px;letter-spacing:.05em;text-transform:uppercase}}
.rvoet{{display:flex;align-items:center;gap:10px;margin-top:4px;flex:1;min-height:0}}
.rvoet .duif{{width:126px;flex:none;margin-left:-6px}}.rvoet .duif svg{{display:block;width:100%}}
.rvoet .ballon{{max-width:650px;font-size:40px}}
.recht{{justify-content:space-between}}
.recht .groot{{font-size:118px;margin-top:26px}}
.recht .plaatsje{{font-size:46px;margin-top:14px}}
.recht .rijn{{margin-top:30px}}
.recht .nieuws{{font-size:70px;line-height:1.14}}
.recht .nieuws.klein{{font-size:40px;line-height:1.16}}
.recht .nieuws.klein small{{display:block;font-family:Plex;font-size:30px;margin-top:4px}}
.recht .held{{width:230px;height:230px}}
.recht .bron{{margin-top:22px}}
.rstuur{{border:5px solid {d.INK};background:{d.WIT};border-radius:28px;padding:16px 26px;font-size:46px;font-weight:700;line-height:1.1;text-align:center;text-wrap:balance}}
.recht .volg{{margin-top:22px}}.recht .volg .duif{{width:110px}}.recht .volg p{{font-size:44px}}.recht .volg p span{{font-size:30px;white-space:nowrap}}
"""

PAS = """() => {
  const uit = {fout: []};
  const regels = el => { const c = getComputedStyle(el);   // aantal tekstregels, zonder rand en binnenruimte
    return Math.round((el.clientHeight - parseFloat(c.paddingTop) - parseFloat(c.paddingBottom)) / parseFloat(c.lineHeight)); };
  const kop = document.getElementById('kop');
  if (kop) {  // grootste letter waarbij de kop in twee regels past en geen woord uitsteekt
    const vak = kop.parentElement; let s = 112;
    const past = n => regels(kop) <= n && kop.getBoundingClientRect().height <= vak.clientHeight + 1 && kop.scrollWidth <= kop.clientWidth + 1;
    for (; s >= 64; s -= 2) { kop.style.fontSize = s + 'px'; if (past(2)) break; }
    if (s < 64) { for (s = 64; s >= 54; s -= 2) { kop.style.fontSize = s + 'px'; if (past(3)) break; } }
    uit.kop = [s, regels(kop)];
    if (s < 54) uit.fout.push('kop past niet');
  }
  const kolom = document.querySelector('.kolom');
  for (const id of ['groot', 'nieuws', 'ballon']) {
    const el = document.getElementById(id); if (!el) continue;
    let s = parseFloat(getComputedStyle(el).fontSize); const min = {groot: 80, nieuws: 40, ballon: 32}[id];
    const teveel = () => kolom.scrollHeight > kolom.clientHeight + 1 || el.scrollWidth > el.clientWidth + 1
      || (id === 'ballon' && regels(el) > 2) || (id === 'groot' && el.getBoundingClientRect().width > kolom.clientWidth + 1)
      || (id === 'nieuws' && s > 54 && regels(el) > 5);
    while (teveel() && s > min) { s -= 2; el.style.fontSize = s + 'px'; }
    uit[id] = s;
    if (teveel()) uit.fout.push(id + ' past niet');
  }
  if (kolom.scrollHeight > kolom.clientHeight + 1) uit.fout.push('kolom te hoog: ' + kolom.scrollHeight);
  for (const el of document.querySelectorAll('.strip,.rmast,.rpil'))
    if (el.scrollWidth > el.clientWidth + 1) uit.fout.push(el.className + ' te breed');
  const strip = document.querySelector('.strip');
  if (strip) { const [a, b] = strip.children; if (a.getBoundingClientRect().right > b.getBoundingClientRect().left - 8) uit.fout.push('strip botst'); }
  const klein = [...document.querySelectorAll('.reel *')].filter(x => !x.closest('.scene') && !x.closest('svg') && x.children.length === 0
    && x.textContent.trim() && parseFloat(getComputedStyle(x).fontSize) < 30).map(x => x.textContent.trim().slice(0, 14));
  if (klein.length) uit.fout.push('letter kleiner dan 30: ' + klein.join(' | '));
  const kader = id => { const el = document.getElementById(id); if (!el) return null; const r = el.getBoundingClientRect(); return [r.x, r.y, r.width, r.height]; };
  const veld = document.getElementById('veld');
  if (veld) { const r = veld.getBoundingClientRect(); uit.veld = [r.x + 6, r.y + 6, r.width - 12, r.height - 12]; }
  uit.tel = kader('tel'); uit.spoor = kader('spoor');
  uit.onder = Math.max(...[...kolom.querySelectorAll('*')].filter(x => !x.closest('.scene')).map(x => x.getBoundingClientRect().bottom));
  return uit; }"""


# ------------------------------------------------------------------ de versie laden en de teksten kiezen
def laad(map_):
    """Leest maak.py (en maak2.py) van één avond en geeft {letter: versie}. Eén avond per Python-proces:
    sommige avonden passen bij het laden de tekenfuncties aan."""
    map_ = pathlib.Path(map_).resolve(); uit = {}
    for f in sorted(map_.glob("maak*.py")):
        spec = importlib.util.spec_from_file_location(f"reelbron_{map_.name}_{f.stem}", f)
        mod = importlib.util.module_from_spec(spec); sys.modules[spec.name] = mod; spec.loader.exec_module(mod)
        for z in getattr(mod, "L", []):
            uit.setdefault(str(z["nr"])[-1].lower(), z)
    if not uit: raise SystemExit(f"geen versies gevonden in {map_}")
    return uit


def kort_nieuws(tekst, maxlen=110):
    """De eerste zin, en de volgende erbij zolang het samen kort blijft (ongeveer zes seconden lezen)."""
    zinnen = [s.strip() for s in re.split(r"(?<=[.!?])\s+", (tekst or "").strip()) if s.strip()]
    uit = ""
    for s in zinnen:
        if uit and len(uit) + 1 + len(s) > maxlen: break
        uit = (uit + " " + s).strip()
    return uit


def teksten(z, info, tellen, haak=None, nieuws=None):
    getuige = z.get("soort") == "getuige"; antw = info.get("antwoord")
    if getuige:
        vraag, vraag2, ballon, ballon2 = info["vraag"], f"{antw}: {info['zin']}", "Roekoe. Niet terugspoelen!", "Roekoe. Zaak gesloten."
    else:
        vraag = z["vraag"]; vraag2 = z.get("vraag2") or (f"Het was {antw}." if antw else "Opgelost.")
        if z["techniek"] == "Echt of nep?": vraag2 = f"{antw} heb ik verzonnen."
        ballon = z["ballon"]
        ballon2 = z.get("ballon2") or ("Roekoe. " + info["zin"][0].upper() + info["zin"][1:] + "." if info.get("zin") else "Roekoe. Zaak gesloten.")
    return dict(haak=haak or vraag, vraag=vraag, vraag2=vraag2, ballon=ballon, ballon2=ballon2,
                nieuws=nieuws or kort_nieuws(z.get("nieuws", "")), antwoord=antw)


def beelden(z):
    """De speelvelden als HTML: vraag en oplossing (en bij Ooggetuige eerst het bewakingsbeeld)."""
    if z.get("soort") == "getuige":
        kijk, info = d.getuige(z["seed"], "kijk"); vraag, _ = d.getuige(z["seed"], "vraag"); opl, _ = d.getuige(z["seed"], "opl")
        return dict(kijk=kijk, vraag=vraag, opl=opl), info
    vraag, info = z["maak"](False); opl, _ = z["maak"](True)
    return dict(vraag=vraag, opl=opl), info


# ------------------------------------------------------------------ de schermen (HTML)
def _spoor():
    """Een spoor van duivenpootjes door de onderste strook. Alleen versiering: daar zet Instagram zijn eigen tekst overheen."""
    stappen, uit = 6, []
    for i in range(stappen):
        f = i / (stappen - 1)
        x = 150 + f * 780; y = 1840 - f * 150 + 14 * math.sin(f * math.pi * 2)
        hoek = math.atan2(-150, 780) + 0.10 * math.cos(f * math.pi * 2)          # looprichting: naar rechts, licht omhoog
        nx, ny = -math.sin(hoek), math.cos(hoek); kant = 1 if i % 2 == 0 else -1
        x += nx * 26 * kant; y += ny * 26 * kant
        d_ = ""
        for teen, lengte in ((-0.95, 30), (0.0, 40), (0.95, 30), (math.pi + 0.25 * kant, 22)):   # drie tenen naar voren, één naar achteren
            a = hoek + teen + 0.12 * kant
            d_ += f"M{x:.1f} {y:.1f}L{x + math.cos(a) * lengte:.1f} {y + math.sin(a) * lengte:.1f}"
        uit.append(f'<path d="{d_}"/>')
    return (f'<svg class="rspoor" viewBox="0 0 {W} {H}" width="{W}" height="{H}"><g fill="none" stroke="{d.INK}" stroke-width="10" '
            f'stroke-linecap="round" opacity=".15">{"".join(uit)}</g></svg>')


SPOOR = _spoor()


def _strip(z, stempel=None):
    sterk = z.get("sterk", 3)
    st = stempel or f"{STERKNAAM[sterk]}<i>{d.STERK[sterk]}</i>"
    return f'<div class="strip"><span>Dagpuzzel · {d.e(z["techniek"])}</span><span class="st">{st}</span></div>'


def _mast(z):
    return f'<div class="mast rmast">De Krant van<b>{d.e(z["plaats"])}</b></div>'


def scherm(z, kop, pil, veld, ballon, stemming, rood=False, balk="klok", pil_ink=False):
    """Eén beeld met het speelveld. balk: 'klok' (teller en tijdbalk worden er per beeld in getekend) of een tekst."""
    onder = '<div id="tel"></div><div id="spoor"></div>' if balk == "klok" else f"<p>{d.e(balk)}</p>"
    pilhtml = f'<span class="rpil ink">{d.e(pil)}</span>' if pil_ink else f'<span class="rpil">{KLOK}{d.e(pil)}</span>'
    return f"""<div class="reel">{_mast(z)}<div class="kolom">{_strip(z)}
<div class="rkopvak"><h1 class="rkop{' rood' if rood else ''}" id="kop">{d.e(kop)}</h1></div>
<div class="rmid">{pilhtml}</div>
<div class="rveld" id="veld"><div class="scene">{veld}</div></div>
<div class="rbalk">{onder}</div>
<div class="rvoet"><div class="duif">{d.duif_svg(stemming)}</div><div class="ballon" id="ballon">{d.e(ballon)}</div></div>
</div>{SPOOR}</div>"""


def scherm_echt(z, t, tellen):
    held = z.get("held", "")
    held = (f'<div class="held">{held[4:]}</div>' if held.startswith("svg:") else
            f'<div class="held">{d.emo(held, 115, 115, 200, rot=-6)}</div>' if held else "")
    if z.get("echt"):   # Echt of nep?: twee echte berichten onder elkaar
        plaats = f'<p class="plaatsje">Twee koppen waren <b>echt</b>. De derde heb ik verzonnen.</p>'
        nieuws = "".join(f'<div class="rijn"><div class="held" style="width:150px;height:150px">{d.emo(c, 75, 75, 132, rot=-6)}</div>'
                         f'<p class="nieuws klein">{d.e(tekst)}<small>Bron: {d.e(bron)}</small></p></div>' for c, tekst, bron, *_ in z["echt"][:2])
        bron = ""
    else:
        plaats = f'<p class="plaatsje"><s>{d.e(z["plaats"])}</s> heet echt <b>{d.e(z["echt_plaats"])}</b></p>'
        nieuws = f'<div class="rijn"><p class="nieuws" id="nieuws">{d.e(t["nieuws"])}</p>{held}</div>'
        bron = f'<p class="bron">Bron: {d.e(z["bron"])}</p>'
    return f"""<div class="reel">{_mast(z)}<div class="kolom recht"><div>{_strip(z, "echt gebeurd")}
<p class="groot" id="groot">Echt gebeurd.</p>{plaats}{nieuws}{bron}</div>
<div><div class="rstuur">Wie ken jij die dit niet in {tellen} tellen kan?</div>
{d.volgblok()}</div></div>{SPOOR}</div>"""


def schermen(z, velden, t, tellen, zonder_oplossing=False):
    """Geeft [(naam, html)] in de volgorde van de Reel."""
    uit = []
    if "kijk" in velden:
        uit.append(("kijk", scherm(z, "Onthoud dit beeld.", f"Je krijgt {KIJKTIJD} tellen", velden["kijk"], "Roekoe. Onthoud alles.", "verdacht")))
        uit.append(("vraag", scherm(z, t["haak"], f"Weet je het nog? {tellen} tellen", velden["vraag"], t["ballon"], "verdacht")))
    else:
        uit.append(("vraag", scherm(z, t["haak"], f"Lukt het in {tellen} seconden?", velden["vraag"], t["ballon"], "verdacht")))
    if zonder_oplossing:
        uit.append(("opl", scherm(z, t["haak"], "Tijd is om!", velden["vraag"], "Roekoe. Ik verklap niks.", "blij", balk="Het antwoord staat in de reacties", pil_ink=True)))
    else:
        uit.append(("opl", scherm(z, t["vraag2"], "Tijd is om!", velden["opl"], t["ballon2"], "blij", rood=True, balk="Had jij 'm op tijd?", pil_ink=True)))
    uit.append(("echt", scherm_echt(z, t, tellen)))
    return uit


def fotografeer(paginas, werkmap):
    """Maakt van elk scherm een PNG en meet waar het speelveld, de teller en de tijdbalk staan."""
    from playwright.sync_api import sync_playwright
    from PIL import Image
    import numpy as np
    werkmap = pathlib.Path(werkmap); werkmap.mkdir(parents=True, exist_ok=True); uit = {}
    chroom = pathlib.Path("/opt/pw-browsers/chromium")
    with sync_playwright() as p:
        br = p.chromium.launch(**({"executable_path": str(chroom)} if chroom.exists() else {}))
        pg = br.new_page(viewport={"width": W, "height": H}, device_scale_factor=1)
        for naam, body in paginas:
            f = werkmap / f"{naam}.html"
            f.write_text(f"<!doctype html><meta charset='utf-8'><style>{d.CSS}{RCSS}</style>{body}", encoding="utf-8")
            pg.goto(f"file://{f}"); pg.evaluate("() => document.fonts.ready"); pg.wait_for_timeout(200)
            maat = pg.evaluate(PAS)
            maat["kapot"] = pg.evaluate("() => [...document.images].filter(i => !i.complete || !i.naturalWidth).map(i => i.src.split('/').pop())")
            if maat["kapot"]: maat["fout"].append("plaatje ontbreekt: " + ", ".join(maat["kapot"]))
            if maat["onder"] > ONDER + 1: maat["fout"].append(f"inhoud loopt door tot y={maat['onder']:.0f}")
            pg.screenshot(path=str(werkmap / f"{naam}.png"))
            uit[naam] = dict(maat=maat, beeld=np.asarray(Image.open(werkmap / f"{naam}.png").convert("RGB"), dtype=np.uint8))
        br.close()
    return uit


# ------------------------------------------------------------------ de film (beeld voor beeld)
class Film:
    def __init__(self, s, tellen, kijktijd, zonder_oplossing=False):
        import numpy as np
        from PIL import ImageFont
        self.np, self.s, self.tellen, self.kijktijd = np, s, tellen, kijktijd
        self.cijfer = {k: ImageFont.truetype(str(d.FONTS / "AbrilFatface-Regular.ttf"), k) for k in range(50, 77)}
        # tijdlijn: lijst van (naam, begin, eind)
        self.delen, t = [], 0.0
        def deel(naam, duur):
            nonlocal t
            self.delen.append((naam, t, t + duur)); t += duur
        if "kijk" in s:
            deel("kijk", kijktijd); deel("knip", T_KNIP)
        deel("vraag", tellen); deel("wis", 0.0 if zonder_oplossing else T_WIS); deel("meng", T_MENG); deel("opl", T_OPL); deel("meng2", 0.3); deel("echt", T_ECHT)
        self.zonder = zonder_oplossing
        self.duur = t
        self.begin = {naam: a for naam, a, _ in self.delen}
        self._vast = {}

    def _klok(self, naam, rest, totaal):
        """Het scherm 'naam' met de tijdbalk en de teller erin getekend; rest = seconden die nog over zijn."""
        from PIL import Image, ImageDraw
        np = self.np; basis = self.s[naam]["beeld"]; m = self.s[naam]["maat"]
        tx, ty, tw, th = m["tel"]; sx, sy, sw, sh = m["spoor"]
        y0, y1 = int(min(ty, sy)) - 14, int(max(ty + th, sy + sh)) + 14; x0, x1 = int(tx) - 10, int(sx + sw) + 4
        stuk = Image.fromarray(basis[y0:y1, x0:x1].copy()); dr = ImageDraw.Draw(stuk)
        a, b = sx + 9 - x0, sx + sw - 9 - x0
        eind = a + (b - a) * max(0.0, rest) / totaal
        if eind - a > 3: dr.rounded_rectangle([a, sy + 9 - y0, eind, sy + sh - 9 - y0], radius=5, fill=ROOD)
        n = math.ceil(rest - 1e-6) if rest > 0 else 0
        spannend = n <= 3
        puls = 0.26 * max(0.0, 1 - ((totaal - rest) % 1) / 0.25) if spannend and rest > 0 else 0.0
        font = self.cijfer[min(76, max(50, int(round(58 * (1 + puls)))))]
        dr.text((tx + tw / 2 - x0, ty + th / 2 - 3 - y0), str(n), font=font, fill=ROOD if spannend else INK, anchor="mm")
        fr = basis.copy(); fr[y0:y1, x0:x1] = np.asarray(stuk)
        return fr

    def _meng(self, a, b, f):
        np = self.np; f = f * f * (3 - 2 * f)
        return (a.astype(np.float32) * (1 - f) + b.astype(np.float32) * f).astype(np.uint8)

    def _wis(self, f):
        """De oplossing schuift van links naar rechts over het speelveld, met een rode lijn ervoor."""
        fr = self.vast("vraag0").copy(); vx, vy, vw, vh = [int(round(v)) for v in self.s["vraag"]["maat"]["veld"]]
        f = f * f * (3 - 2 * f); x = vx + int(round(vw * f))
        fr[vy:vy + vh, vx:x] = self.s["opl"]["beeld"][vy:vy + vh, vx:x]
        if 0 < f < 1:
            fr[vy:vy + vh, max(vx, x - 10):x] = ROOD
            fr[vy:vy + vh, x:min(vx + vw, x + 4)] = WIT
        return fr

    def vast(self, sleutel):
        if sleutel not in self._vast:
            if sleutel == "vraag0": self._vast[sleutel] = self._klok("vraag", 0, self.tellen)
            elif sleutel == "kijk0": self._vast[sleutel] = self._klok("kijk", 0, self.kijktijd)
            elif sleutel == "wis1": self._vast[sleutel] = self.vast("vraag0") if self.zonder else self._wis(1.0)
            else: self._vast[sleutel] = self.s[sleutel]["beeld"]
        return self._vast[sleutel]

    def beeld(self, t):
        for naam, a, b in self.delen:
            if t < b or naam == "echt": break
        f = min(1.0, max(0.0, (t - a) / max(b - a, 1e-9)))
        if naam == "kijk": return self._klok("kijk", self.kijktijd - (t - a), self.kijktijd)
        if naam == "knip": return self._meng(self.vast("kijk0"), self._klok("vraag", self.tellen, self.tellen), f)
        if naam == "vraag": return self._klok("vraag", self.tellen - (t - a), self.tellen)
        if naam == "wis": return self._wis(f)
        if naam == "meng": return self._meng(self.vast("wis1"), self.vast("opl"), f)
        if naam == "opl": return self.vast("opl")
        if naam == "meng2": return self._meng(self.vast("opl"), self.vast("echt"), f)
        return self.vast("echt")

    def stil(self):
        """Vijf momenten om te keuren."""
        b = self.begin
        lijst = [("1-start", b.get("kijk", b["vraag"])), ("2-aftellen", b["vraag"] + self.tellen - 2.6),
                 ("3-onthulling", b["wis"] + (b["meng"] - b["wis"]) * .55), ("4-oplossing", b["opl"] + 1.0), ("5-echt", b["echt"] + 2.0)]
        return [(naam, round(ts * FPS) / FPS) for naam, ts in lijst]      # precies op een beeld


def geluid(film, pad):
    """Eigen geluid (rechtenvrij): tikken bij het aftellen, een oplopend riedeltje bij de onthulling, een bel en 'roe-koe'."""
    import numpy as np
    SR = 48000; g = np.zeros(int(SR * film.duur) + SR, dtype=np.float64)

    def toon(start, freq, duur, sterkte, verval, boventonen=(1.0,), tril=0.0):
        n = int(SR * duur); t = np.arange(n) / SR
        golf = sum(a * np.sin(2 * np.pi * freq * (i + 1) * t) for i, a in enumerate(boventonen))
        env = np.exp(-t / verval) * np.minimum(1.0, t / 0.004)
        if tril: env = env * (1 - 0.35 * (0.5 + 0.5 * np.sin(2 * np.pi * tril * t)))
        i0 = int(SR * start); g[i0:i0 + n] += sterkte * golf * env

    def tikken(begin, aantal):
        for s in range(int(aantal)):
            laatste = s >= aantal - 3
            toon(begin + s, 1250 if s % 2 == 0 else 950, 0.08, 0.20 + (0.10 if laatste else 0), 0.014)
            if laatste: toon(begin + s + 0.5, 1500, 0.06, 0.22, 0.010)
        toon(begin + aantal, 311.13, 0.34, 0.34, 0.09, (1.0, 0.5, 0.3)); toon(begin + aantal, 155.56, 0.34, 0.30, 0.09, (1.0, 0.4))   # tijd is om

    b = film.begin
    if "kijk" in b: tikken(b["kijk"], film.kijktijd)
    tikken(b["vraag"], film.tellen)
    ladder = [523.25, 587.33, 659.25, 783.99, 880.0, 1046.5, 1174.66, 1318.51]
    wis = b["meng"] - b["wis"]
    if wis > 0.5:
        for i, f in enumerate(ladder): toon(b["wis"] + 0.08 + i * (wis - 0.2) / len(ladder), f, 0.30, 0.15, 0.08, (1.0, 0.25))
    toon(b["meng"], 1046.5, 2.4, 0.26, 0.38, (1.0, 0.45, 0.2)); toon(b["meng"], 1567.98, 2.4, 0.16, 0.34, (1.0, 0.3))   # bel
    toon(b["echt"] - 0.05, 470, 0.20, 0.30, 0.10, (1.0, 0.35, 0.12), tril=28)                                          # roe
    toon(b["echt"] + 0.20, 392, 0.55, 0.34, 0.22, (1.0, 0.35, 0.12), tril=24)                                          # koe
    g = g[:int(SR * film.duur)]
    g = g / max(float(np.max(np.abs(g))), 1e-9) * 0.8
    with wave.open(str(pad), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((g * 32767).astype("<i2").tobytes())
    rms = float(np.sqrt(np.mean(g ** 2)))
    return dict(piek=round(float(np.max(np.abs(g))), 3), rms=round(rms, 4), seconden=round(len(g) / SR, 2))


def ffmpeg_pad():
    p = shutil.which("ffmpeg")
    if p: return p
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except ImportError:
        raise SystemExit("ffmpeg ontbreekt: pip install imageio-ffmpeg (gratis) of installeer ffmpeg")


def film_schrijven(film, wav, uit, stilmap=None):
    """Schrijft de MP4 zoals Instagram hem vraagt: H.264 high, yuv420p, precies 30 beelden per seconde, gesloten GOP van 4 seconden,
    AAC 48 kHz stereo, moov vooraan en geen edit list. Beeld en geluid worden apart gemaakt en dan samengevoegd:
    in één keer schuift ffmpeg het beeld 21 milliseconden op om de aanloop van het geluid weg te werken."""
    from PIL import Image
    ff = ffmpeg_pad(); uit = pathlib.Path(uit); tmp = pathlib.Path(wav).parent
    beeld, klank = tmp / "beeld.mp4", tmp / "klank.m4a"
    cmd = [ff, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-vf", "scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p",
           "-c:v", "libx264", "-profile:v", "high", "-level:v", "4.1", "-preset", "medium", "-tune", "animation", "-refs", "4", "-crf", "19", "-bf", "0",
           "-g", str(FPS * 4), "-keyint_min", str(FPS * 4), "-sc_threshold", "0", "-flags", "+cgop",
           "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", "-use_editlist", "0", str(beeld)]
    pijp = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    aantal = int(round(film.duur * FPS)); stil = dict(film.stil()) if stilmap else {}
    vorige, vorige_bytes = None, None
    for i in range(aantal):
        t = i / FPS; fr = film.beeld(t)
        if fr is not vorige: vorige, vorige_bytes = fr, fr.tobytes()     # stilstaande stukken niet opnieuw omzetten
        pijp.stdin.write(vorige_bytes)
        for naam, ts in stil.items():
            if round(ts * FPS) == i: Image.fromarray(fr).save(pathlib.Path(stilmap) / f"{naam}.jpg", quality=88)
    pijp.stdin.close()
    if pijp.wait() != 0: raise SystemExit("ffmpeg gaf een fout bij het beeld")
    stappen = [[ff, "-y", "-loglevel", "error", "-i", str(wav), "-c:a", "aac", "-b:a", "128k", "-ac", "2", "-ar", "48000", "-use_editlist", "0", str(klank)],
               [ff, "-y", "-loglevel", "error", "-i", str(beeld), "-i", str(klank), "-map", "0:v:0", "-map", "1:a:0", "-c", "copy",
                "-movflags", "+faststart", "-use_editlist", "0", "-t", f"{film.duur:.3f}", str(uit)]]
    for stap in stappen:
        if subprocess.run(stap).returncode != 0: raise SystemExit("ffmpeg gaf een fout bij het samenvoegen")
    return aantal


# ------------------------------------------------------------------ keuren
def mp4_dozen(pad):
    """Leest de opbouw van de MP4 zonder hulpprogramma: volgorde van de hoofddozen, duur, maat en of er een edit list in zit."""
    data = pathlib.Path(pad).read_bytes(); uit = dict(top=[], elst=False, codecs=[])

    def loop(a, b, diep):
        while a + 8 <= b:
            n, soort = struct.unpack(">I4s", data[a:a + 8]); kop = 8
            if n == 1: n = struct.unpack(">Q", data[a + 8:a + 16])[0]; kop = 16
            if n < 8: break
            soort = soort.decode("latin1")
            if diep == 0: uit["top"].append(soort)
            if soort == "elst": uit["elst"] = True
            if soort == "mvhd":
                v = data[a + kop]
                schaal, duur = struct.unpack(">IQ", data[a + kop + 20:a + kop + 32]) if v == 1 else struct.unpack(">II", data[a + kop + 12:a + kop + 20])
                uit["duur"] = round(duur / schaal, 3)
            if soort == "tkhd":
                bw, bh = struct.unpack(">II", data[a + n - 8:a + n])
                if bw: uit["maat"] = [bw >> 16, bh >> 16]
            if soort == "stsd": uit["codecs"].append(data[a + kop + 12:a + kop + 16].decode("latin1"))
            if soort in ("moov", "trak", "mdia", "minf", "stbl", "edts"): loop(a + kop, a + n, diep + 1)
            a += n
    loop(0, len(data), 0)
    uit["mb"] = round(len(data) / 1e6, 2)
    return uit


def keur_mp4(pad, film):
    m = mp4_dozen(pad); fout = []
    if "moov" not in m["top"] or "mdat" not in m["top"] or m["top"].index("moov") > m["top"].index("mdat"): fout.append("moov staat niet vooraan")
    if m["elst"]: fout.append("er zit een edit list in")
    if m.get("maat") != [W, H]: fout.append(f"maat is {m.get('maat')}")
    if sorted(m["codecs"]) != ["avc1", "mp4a"]: fout.append(f"codecs: {m['codecs']}")
    if not (3 <= m.get("duur", 0) <= 90): fout.append(f"duur {m.get('duur')} s")
    if abs(m.get("duur", 0) - film.duur) > 0.2: fout.append(f"duur {m.get('duur')} s wijkt af van de tijdlijn ({film.duur:.2f} s)")
    if m["mb"] > 8: fout.append(f"bestand is {m['mb']} MB (meer dan 8)")
    return m, fout


def bijschrift(z, t, tellen, zonder_oplossing=False):
    """Bijschrift voor de Reel: de zoekwoorden staan vooraan, daarna één vraag aan de kijker."""
    bron = z.get("bron", "")
    plek = f" in {z['echt_plaats']}" if z.get("echt_plaats") and not z.get("echt") else ""
    regels = [d.zoekregel(z["techniek"], t["haak"], tellen),
              "",
              ("Het antwoord staat in de eerste reactie. " if zonder_oplossing else "") + "Had jij 'm op tijd? Zet het in de reacties.",
              f"Wie ken jij die dit niet in {tellen} tellen kan?",
              "",
              f"Het nieuws erachter is echt gebeurd{plek}." + (f" Bron: {bron}." if bron else ""),
              "Fictie, losjes naar echt nieuws. Gemaakt met AI. Tekeningen: Twemoji (CC-BY 4.0).",
              d.hashtags(z["techniek"])]
    return "\n".join(regels) + "\n"


def eerste_reactie(z, t, gekeurde_reactie=None):
    """De reactie die direct onder de Reel komt: uitleg en de link naar de bron. Bestaat er al een gekeurde
    oplossing-reactie van de versie, dan is dat de tekst."""
    if gekeurde_reactie and gekeurde_reactie.strip(): return gekeurde_reactie.strip() + "\n"
    regels = [f"Roekoe. Antwoord: {t['vraag2']}"]
    if z.get("echt_plaats") and not z.get("echt"): regels.append(f"{z['plaats']} = {z['echt_plaats']}. {z.get('nieuws', '')}".strip())
    if z.get("bron"): regels.append(f"Naar: {z['bron']}" + (f": {z['url']}" if z.get("url") else ""))
    regels += ["Personages zijn verzonnen.", "Roekoe. Zaak gesloten."]
    return "\n".join(regels) + "\n"


def verschoven(z, info, t, gekeurd):
    """De tekenfuncties veranderen soms. Dan tekent dezelfde seed een andere puzzel dan de gekeurde dia's, en klopt een
    antwoord dat in de tekst staat niet meer. Geeft een lijst met wat er niet klopt."""
    fout = []; antw = info.get("antwoord")
    oud = (gekeurd or {}).get("controle", {}).get("antwoord")
    if oud is not None and antw is not None and str(oud) != str(antw):
        fout.append(f"de puzzel is veranderd sinds de keuring: antwoord was {oud}, is nu {antw}")
    if isinstance(antw, str) and len(antw) == 1 and antw.isalpha() and z.get("soort") != "getuige":
        los = set(re.findall(r"(?<![\w'])([A-J])(?![\w'])", t["vraag2"] + " " + t["ballon2"]))
        if los and antw not in los: fout.append(f"de tekst noemt {', '.join(sorted(los))}, het antwoord is {antw}")
    return fout


def keurblad(uit, hoogte=768):
    """Zet de losse keurbeelden naast elkaar in één plaatje: keurblad.jpg. Dat is wat je bekijkt vlak voor het plaatsen."""
    from PIL import Image
    uit = pathlib.Path(uit); beelden_ = [Image.open(f).convert("RGB") for f in sorted((uit / "keur").glob("*.jpg"))]
    if not beelden_: return None
    b = round(hoogte * W / H); gat = 12
    blad = Image.new("RGB", (len(beelden_) * (b + gat) + gat, hoogte + 2 * gat), INK)
    for i, im in enumerate(beelden_): blad.paste(im.resize((b, hoogte), Image.LANCZOS), (gat + i * (b + gat), gat))
    blad.save(uit / "keurblad.jpg", quality=84)
    return uit / "keurblad.jpg"


def maak_reel(z, uit, tellen=None, haak=None, nieuws=None, alleen_stil=False, zonder_oplossing=False, gekeurd=None, toch=False, reactie=None):
    """Maakt de Reel van versie z in map uit. Geeft het verslag (ook in reel.json).
    gekeurd = de info.json van de gekeurde versie; reactie = de gekeurde oplossing-reactie; toch = ook maken als de soort als ongeschikt staat."""
    from PIL import Image
    uit = pathlib.Path(uit); uit.mkdir(parents=True, exist_ok=True); keurmap = uit / "keur"; keurmap.mkdir(exist_ok=True)
    velden, info = beelden(z)
    geschikt = REELTIJD.get(z["techniek"], 15)
    tellen = int(tellen or geschikt or 20)
    t = teksten(z, info, tellen, haak, nieuws)
    fout = []
    if geschikt is None and not toch: fout.append(f"{z['techniek']} staat als ongeschikt voor een Reel (te veel lezen of rekenen)")
    fout += verschoven(z, info, t, gekeurd)
    if info.get("uniek") is not True or info.get("elke_aanwijzing_nodig", True) is not True: fout.append("niet precies één oplossing")
    if not z.get("echt") and not t["nieuws"]: fout.append("geen nieuwszin")
    with tempfile.TemporaryDirectory() as tmp:
        s = fotografeer(schermen(z, velden, t, tellen, zonder_oplossing), tmp)
        for naam, v in s.items(): fout += [f"{naam}: {f}" for f in v["maat"]["fout"]]
        film = Film(s, tellen, KIJKTIJD, zonder_oplossing)
        verslag = dict(bron=str(z["nr"]), techniek=z["techniek"], plaats=z["plaats"], echt_plaats=z.get("echt_plaats", ""), tellen=tellen,
                       teksten=t, url=z.get("url", ""), duur=round(film.duur, 2), kop={n: v["maat"].get("kop") for n, v in s.items() if v["maat"].get("kop")},
                       tijdlijn=[[n, round(a, 2), round(b, 2)] for n, a, b in film.delen], zonder_oplossing=zonder_oplossing)
        if alleen_stil:
            for naam, ts in film.stil(): Image.fromarray(film.beeld(ts)).save(keurmap / f"{naam}.jpg", quality=88)
        else:
            verslag["geluid"] = geluid(film, pathlib.Path(tmp) / "geluid.wav")
            verslag["beelden"] = film_schrijven(film, pathlib.Path(tmp) / "geluid.wav", uit / "reel.mp4", keurmap)
            verslag["mp4"], f2 = keur_mp4(uit / "reel.mp4", film); fout += f2
            if verslag["geluid"]["rms"] < 0.005: fout.append("geluid is bijna stil")
            Image.fromarray(film.beeld(0.0)).save(uit / "omslag.jpg", quality=92)
            (uit / "caption.txt").write_text(bijschrift(z, t, tellen, zonder_oplossing), encoding="utf-8")
            (uit / "reactie.txt").write_text(eerste_reactie(z, t, reactie), encoding="utf-8")
    keurblad(uit)
    verslag["fout"] = fout; verslag["ok"] = not fout
    json.dump(verslag, open(uit / "reel.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return verslag


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Maakt een Reel van een uitgewerkte versie.")
    ap.add_argument("map"); ap.add_argument("letter", nargs="?")
    ap.add_argument("--alle", action="store_true"); ap.add_argument("--stil", action="store_true"); ap.add_argument("--uit")
    ap.add_argument("--tellen", type=int); ap.add_argument("--haak"); ap.add_argument("--nieuws"); ap.add_argument("--zonder-oplossing", action="store_true")
    ap.add_argument("--toch", action="store_true", help="ook maken als de soort als ongeschikt voor een Reel staat")
    a = ap.parse_args()
    versies = laad(a.map)
    letters = sorted(versies) if a.alle else [(a.letter or "").lower()]
    if not a.alle and letters[0] not in versies: raise SystemExit(f"versie {a.letter!r} niet gevonden; wel: {', '.join(sorted(versies))}")
    slecht = 0
    for l in letters:
        z = versies[l]; nr = str(z["nr"]).lower()
        uit = pathlib.Path(a.uit) / nr if (a.uit and a.alle) else pathlib.Path(a.uit) if a.uit else pathlib.Path("reels") / nr
        try: gekeurd = json.load(open(pathlib.Path(a.map) / l / "info.json", encoding="utf-8"))
        except (OSError, ValueError): gekeurd = None
        try: reactie = (pathlib.Path(a.map) / l / "oplossing-reactie.txt").read_text(encoding="utf-8")
        except OSError: reactie = None
        v = maak_reel(z, uit, a.tellen, a.haak, a.nieuws, a.stil, a.zonder_oplossing, gekeurd, a.toch, reactie)
        print(("OK  " if v["ok"] else "FOUT"), nr, f"{z['techniek']:18s}", f"{v['duur']} s", v.get("mp4", {}).get("mb", ""), "MB" if "mp4" in v else "", "; ".join(v["fout"]))
        slecht += not v["ok"]
    sys.exit(1 if slecht else 0)
