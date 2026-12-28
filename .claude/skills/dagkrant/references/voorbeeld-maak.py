"""Voorbeeld van kandidaten/NNN/maak.py met de technieken uit duif4.py. Kopieer, vervang ALLES door het nieuws van de dag en
kies per versie een techniek uit `mix.py kies NNN`. De oudere technieken staan in kandidaten/008 t/m 010 (maak.py).
Proefdruk van dit bestand: python3 .claude/skills/dagkrant/references/voorbeeld-maak.py /tmp/proef  (nooit in kandidaten/ zetten)
Mag per versie erbij: tellen=20 (seconden op de cover en in de Reel, anders het aantal van de soort) en alt="één zin over de tekening"
(voor de alt-tekst). Die doen pas iets als de schakelaar ervoor aan staat: zie SKILL.md, Schakelaars."""
import pathlib, sys
HIER = pathlib.Path(__file__).resolve().parent
REPO = next(p for p in HIER.parents if (p / ".claude").is_dir())
sys.path.insert(0, str(REPO / ".claude/skills/dagkrant/scripts"))
import bouw, duif4 as v
L = []
def z(letter, techniek, vraag, maak, **k):
    L.append(dict(dict(nr=f"000-{letter}", techniek=techniek, vraag=vraag, maak=maak, plaats="Proefdorp", kop="Proefdruk", ballon="Roekoe. Kijk goed.",
                       held="1f98a", echt_plaats="Proef", nieuws="Dit is een proefdruk.", bron="Geen", url=""), **k))

z("A", "Weegschaal", "Hoeveel muizen houden dit recht?", lambda o: v.weeg(3, items=("1f418", "1f43b", "1f98a", "1f42d"), opl=o), vraag2="8 muizen.")
z("B", "Verstopveld", "Onder welke letter ligt een cadeau?", lambda o: v.verstop(2, buit="1f381", opl=o))
z("C", "Rebus", "Welk woord staat hier?", lambda o: v.rebus([("1f431", "KAT", "-T"), ("1f355", "PIZZA", "-IZZA"), ("2b50", "STER", "-ER"), ("1f43b", "BEER", "B=O -EER"), ("tekst", "K")], "KAPSTOK", opl=o))
z("D", "Woordzoeker", "Welk woord staat er niet in?", lambda o: v.woordzoeker(4, opl=o))
z("E", "Kaats de straal", "Waar komt het licht eruit?", lambda o: v.straal(5, bron="1f56f", opl=o))
z("F", "Lucifers", "Verleg 1 lucifer. Maak de som goed.", lambda o: v.lucifers(6, opl=o))
z("G", "Tel mee", "Hoeveel pinguïns tel je?", lambda o: v.tel(7, doel="1f427", lokkers=("1f426", "1f986", "1f54a"), opl=o))
z("H", "Wie liegt?", "Eén spreekt de waarheid. Wie was het?", lambda o: v.liegt(8, opl=o))
z("I", "Patroon", "Wat hoort op het vraagteken?", lambda o: v.patroon(9, opl=o))
z("J", "Gedraaid", "Welke is een spiegelbeeld?", lambda o: v.gedraaid(3, opl=o))
z("K", "Spring mee", "Welke start komt bij de buit?", lambda o: v.spring(4, opl=o))
z("L", "Onderop", "Welke stok ligt helemaal onderop?", lambda o: v.onderop(5, opl=o))
if __name__ == "__main__":
    uit = pathlib.Path(sys.argv[1]); uit.mkdir(parents=True, exist_ok=True)
    sys.exit(0 if bouw.bouw(uit, L, alleen=sys.argv[2:]) else 1)   # in kandidaten/NNN/maak.py: bouw.bouw(HIER, L)
