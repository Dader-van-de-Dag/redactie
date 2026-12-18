---
name: dagkrant
description: Maakt, keurt en plaatst de dagelijkse puzzel van Dader van de Dag (De Krant van ..., met Detective Duif). Bij nieuwe editie, nieuwsjacht, renderen, plaatsen, oplossing, reacties of weekrapport.
---

# Dagkrant — de redactie van Dader van de Dag

Elke dag één editie: luchtig nieuws wordt een verzonnen puzzel in een verzonnen plaats, opgelost door Detective Duif. Lees eerst `references/inspecteur-duif.md` als je tekst voor de duif schrijft.

## Modi

| Modus | Trigger | Wat je doet |
|---|---|---|
| Nieuwsjacht | eerste stap van "maak editie" en van de avondtaak | Zoek kandidaat-berichten van de laatste 72 uur, toets ze aan `references/nieuwsfilter.md`, kies er **3** (zo verschillend mogelijk: soort voorwerp, regio, toon). Te weinig vers nieuws → vul aan met `voorraad.md` of ouder nieuws (tot 7 dagen, of tijdloos archief) en zeg dat er eerlijk bij. |
| Editie maken | na Nieuwsjacht | Schrijf per bericht een volledige `editie.json` volgens `references/voorbeeld-editie-001.json` en `references/puzzelregels.md`, in `kandidaten/NNN/a`, `/b` en `/c`. Varieer tussen de drie in dader-rol, plekken, type aanwijzing en moeilijkheid. Plaatsnaam volgens `references/plaatsnamen.md`. Per optie ook `caption.txt` (sjabloon in `references/publiceren.md`), `oplossing-reactie.txt` (reactietekst voor de dag erna) en `notitie.txt` (één zin: bron, leeftijd, niveau, afweging). |
| Renderen & keuren | na Editie maken | Per optie `python3 scripts/render.py kandidaten/NNN/<x>/editie.json kandidaten/NNN/<x>/` (NNN = hoogste nummer in `edities/` én `kandidaten/` + 1). AFGEKEURD of TE VEEL TEKST → repareren en opnieuw, max 3 keer. Bekijk alle negen JPEG's met Read en loop de checklist hieronder per optie af. Een optie die niet door de keuring komt, vervang je door een nieuwe. |
| Klaarzetten | na keuren | Schrijf `kandidaten/NNN/oplossing-vorige.txt` (story + reactietekst voor de oplossing van de vorige post). Draai `python3 scripts/keuzepagina.py kandidaten/NNN edities/<vorige> <aanbevolen letter>` en werk het artifact "Kies de editie van morgen" bij (slug in `logboek.md`) met `index.html` en alle JPEG's op dezelfde paden (mode replace). Commit `kandidaten/NNN/` naar main. Logboekrij: status "Wacht op keuze (A/B/C)", leeg vinkje. Meld Jarno de link naar de keuzepagina, de drie opties in één regel elk en je aanrader. |
| Keuze verwerken | als Jarno een letter kiest | Kopieer `kandidaten/NNN/<x>/` naar `edities/NNN/` (zonder notitie.txt), voeg de rij toe aan `gebruikt.md`, commit en push naar main. Logboek: status "Gekozen: <x>", vinkje aan als hij ook akkoord gaf. Niet gekozen opties blijven in `kandidaten/` en mogen later terug als voorraad. |
| Plaatsen | ochtendtaak | Alleen edities in `edities/NNN/` met vinkje (of als het logboek op Zelfstandig staat). Staat er alleen `kandidaten/NNN/` en is er geen keuze: niets plaatsen, logboek "Geen keuze, niet geplaatst" (bij Zelfstandig: plaats de aanrader). Carousel (cover + puzzel) via Windsor `instagram` → `create_carousel_post`, met de raw-URL's uit GitHub en `is_ai_generated: true`. |
| Oplossing | ochtendtaak, dag erna | Plaats `03-oplossing.jpg` als story en als eerste reactie onder de post van gisteren: dader, plaats, bron met link. |
| Reacties | middag- en avondtaak | Beantwoord max 10 reacties in de stem van de duif. Goede antwoorden niet bevestigen vóór de oplossing. Spam, haat of persoonlijke info: verbergen, niet reageren. |
| Weekrapport | zondag | Bereik, saves, volgers, beste en slechtste editie, één experiment voor volgende week, in het logboek. |

## Keurchecklist (per optie alles ja, anders niet klaarzetten)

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
- Minder dan drie uitgewerkte opties klaarzetten (Jarno wil elke avond kunnen kiezen).
- Betalen, upgraden of een abonnement starten. Budget is €0.
- Jarno's naam, gezicht of persoonlijke accounts gebruiken of noemen.
- Een echte persoon of organisatie als dader neerzetten.
