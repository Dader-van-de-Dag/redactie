# Puzzelregels

Doel: een puzzel van 2–4 minuten die precies één oplossing heeft.

## Vorm
- 3 verdachten, 3 plekken, 3–5 aanwijzingen. Iedereen is op een andere plek.
- De dader is wie op de plek van het spoor was (`logica.dader_plek`).
- Elke aanwijzing staat ook formeel in `logica.feiten` als `["is", naam, plek]` of `["niet", naam, plek]`. Afgeleide kennis (handschoenen, paraplu) vertaal je naar dat feit.
- render.py lost het op en keurt af bij 0 of meer dan 1 oplossing.

## Kwaliteit
- Minstens één aanwijzing vraagt een tussenstap (A heeft X niet → A was niet op plek Y).
- De notitie bij een verdachte geeft sfeer, geen oplossing.
- De dader is nooit de partij die in het echte bericht verantwoordelijk lijkt (aannemer, eigenaar, gemeente).
- Varieer per editie: wie de dader is (rol), het type aanwijzing, de plekken.
- Moeilijkheid: maandag t/m vrijdag makkelijk; zaterdag en zondag (weekendeditie) een extra aanwijzing en een extra stap.

## Teksten en lengtes (anders TE VEEL TEKST)
| Veld | Max |
|---|---|
| kop | 22 tekens |
| intro | 120 tekens |
| notitie per verdachte | 65 tekens |
| aanwijzing | 70 tekens |
| uitleg-stap | 140 tekens |
| duif_zegt | 90 tekens |

`uiterlijk` per verdachte: pet, knot, muts, bakker, kaal of krullen. Gebruik drie verschillende.
