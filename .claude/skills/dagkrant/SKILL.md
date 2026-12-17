---
name: dagkrant
description: Maakt, keurt en plaatst de dagelijkse puzzel van Dader van de Dag (De Krant van ..., met Detective Duif). Bij nieuwe editie, nieuwsjacht, renderen, plaatsen, oplossing, reacties of weekrapport.
---

# Dagkrant — de redactie van Dader van de Dag

Elke dag één editie: luchtig nieuws wordt een verzonnen puzzel in een verzonnen plaats, opgelost door Detective Duif. Lees eerst `references/inspecteur-duif.md` als je tekst voor de duif schrijft.

## Modi

| Modus | Trigger | Wat je doet |
|---|---|---|
| Nieuwsjacht | eerste stap van "maak editie" en van de avondtaak | Zoek 5 kandidaat-berichten van de laatste 72 uur, toets ze aan `references/nieuwsfilter.md`, kies er 1. Niets bruikbaars → pak het oudste item uit `voorraad.md` in de repo. |
| Editie maken | na Nieuwsjacht | Schrijf `editie.json` volgens `references/voorbeeld-editie-001.json` en `references/puzzelregels.md`. Plaatsnaam volgens `references/plaatsnamen.md`. |
| Renderen & keuren | na Editie maken | `python3 scripts/render.py edities/NNN/editie.json edities/NNN/` (NNN = hoogste nummer in de repo + 1). AFGEKEURD of TE VEEL TEKST → repareren en opnieuw, max 3 keer. Bekijk daarna alle drie de JPEG's met Read en loop de checklist hieronder af. |
| Klaarzetten | na keuren | Commit `edities/NNN/` naar de repo, zet een rij met een leeg vinkje in het logboek (status Wacht op akkoord). Het vinkje zet Jarno, of jij na zijn expliciete akkoord in de chat. |
| Plaatsen | ochtendtaak | Alleen edities met vinkje (of als het logboek op Zelfstandig staat). Carousel (cover + puzzel) via Windsor `instagram` → `create_carousel_post`, met de raw-URL's uit GitHub en `is_ai_generated: true`. |
| Oplossing | ochtendtaak, dag erna | Plaats `03-oplossing.jpg` als story en als eerste reactie onder de post van gisteren: dader, plaats, bron met link. |
| Reacties | middag- en avondtaak | Beantwoord max 10 reacties in de stem van de duif. Goede antwoorden niet bevestigen vóór de oplossing. Spam, haat of persoonlijke info: verbergen, niet reageren. |
| Weekrapport | zondag | Bereik, saves, volgers, beste en slechtste editie, één experiment voor volgende week, in het logboek. |

## Keurchecklist (alles ja, anders niet klaarzetten)

1. Nieuws komt door het filter (geen dood, geweld, kinderen, lopende zaak, politiek, echte privépersoon).
2. Personages, dader en plaatsnaam zijn verzonnen; de dader lijkt niet op een echte betrokkene uit het bericht.
3. render.py gaf OK: precies één oplossing, geen tekst te lang.
4. Plaatsnaam bestaat niet echt (zoek hem één keer op) en is niet spottend.
5. Geen zin uit het nieuwsbericht overgenomen; alleen feiten, eigen woorden.
6. Bron (medium, datum, link) staat in de oplossing.
7. Duif klinkt als Duif: kort, droog, opent met "Roekoe."; de oplossing sluit af met "Roekoe. Zaak gesloten." Huisregels in het logboek gaan voor.

## Publiceren

Zie `references/publiceren.md`: repo-structuur, raw-URL's, Windsor-acties, wat te doen als Windsor een fout geeft (twee pogingen, dan logboek: Mislukt + reden, niets forceren).

## Nooit

- Iets plaatsen zonder vinkje zolang het logboek op Eerst keuren staat.
- Betalen, upgraden of een abonnement starten. Budget is €0.
- Jarno's naam, gezicht of persoonlijke accounts gebruiken of noemen.
- Een echte persoon of organisatie als dader neerzetten.
