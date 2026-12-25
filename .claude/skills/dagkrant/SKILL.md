---
name: dagkrant
description: Maakt, keurt en plaatst de dagelijkse puzzel van Dader van de Dag (De Krant van ..., met Detective Duif). Bij nieuwe editie, nieuwsjacht, renderen, plaatsen, oplossing, reacties of weekrapport.
---

# Dagkrant — de redactie van Dader van de Dag

Elke dag één editie: luchtig nieuws wordt een verzonnen puzzel in een verzonnen plaats, opgelost door Detective Duif. Lees eerst `references/inspecteur-duif.md` als je tekst voor de duif schrijft.

## Modi

| Modus | Trigger | Wat je doet |
|---|---|---|
| Nieuwsjacht | eerste stap van "maak editie" en van de avondtaak | Zoek kandidaat-berichten van de laatste 72 uur, toets ze aan `references/nieuwsfilter.md`, kies er **5** (zo verschillend mogelijk: voorwerp, dier, regio, toon). Te weinig vers nieuws → vul aan met `voorraad.md` of ouder nieuws (tot 14 dagen, of tijdloos archief) en zeg de leeftijd eerlijk in notitie.txt. |
| Editie maken | na Nieuwsjacht | **Vijf opties, vijf verschillende speurtechnieken** (Detective Duif 2.0), allemaal op het zwaarste niveau (●●●). Technieken in `scripts/duif2.py`: Zoek 'm, Eén is anders, Volg de draad, Verschillen (niet bij kerststal/religie), Wie was het? (`zwaar=True`, 8 verdachten), Kraak de code, Ooggetuige, Schaduwspel, Echt of nep (alleen zondag). Plus zes in `scripts/duif3.py` (sinds 18-12, Jarno wil meer variatie): Reken mee (emoji-sommen met valkuilen), Doolhof, Sudoku (6x6 plaatjes), Wie woont waar? (logica, 4 huizen), Welk stukje past?, en sinds 23-12 `verschillen` (zeven kleine verschillen in een eigen scène, zie `kandidaten/008/maak.py`). Zware varianten sinds 24-12 in `kandidaten/009/maak.py`: `schaduw6` (zes gedraaide schaduwen) en `bokken` (één mist een detail, kijkrichting telt niet). Sinds 25-12 in `duif3.py`: `kubus` (welke van zes kubussen vouw je van de bouwplaat?) en `beeldcode` (Kraak de code zonder sleutel: letters uit drie plaatjes), zie `kandidaten/010/maak.py`. Voorbeeld: `kandidaten/003/maak2.py`. Kies elke avond minstens twee technieken die de vorige avond niet in de vijf zaten. Kies per bericht de techniek die er het best bij past en wissel af met de vorige dagen (zie `gebruikt.md`, kolom Techniek): nooit twee dagen achter elkaar dezelfde. Schrijf `kandidaten/NNN/maak.py` naar het voorbeeld van `kandidaten/003/maak.py` (per optie plaats, kop, vraag, seed, held, echt_plaats, nieuws, bron, url) en draai het: het rendert alle dia's naar `kandidaten/NNN/a..e/` met `info.json`. Per optie ook `caption.txt`, `oplossing-reactie.txt` en `notitie.txt` (één zin: bron, leeftijd, wat de puzzel pittig maakt). Plaatsnaam volgens `references/plaatsnamen.md`. |
| Renderen & keuren | na Editie maken | maak.py meldt per optie `uniek=True` (en bij Wie was het? `elke_aanwijzing_nodig=True`), anders seed wijzigen en opnieuw. NNN = hoogste nummer in `edities/` én `kandidaten/` + 1. Bekijk alle dia's met Read (contactblad met PIL mag) en loop de checklist per optie af: past de figuur (held, buit) bij het nieuws, geen tekst over de rand, oplossing klopt. Een optie die niet door de keuring komt, vervang je. |
| Klaarzetten | na keuren | Schrijf `kandidaten/NNN/oplossing-vorige.txt` (story + reactietekst voor de oplossing van de post van vandaag). Draai `python3 scripts/keuzepagina.py kandidaten/NNN edities/<vorige> <aanbevolen letter>` en werk het artifact "Kies de editie van morgen" bij (slug in `logboek.md`; publish_files, mode replace, index.html en alle JPEG's op dezelfde paden). Commit `kandidaten/NNN/` naar main. Logboekrij: status "Wacht op keuze (A–E)", leeg vinkje. Meld Jarno de link naar de keuzepagina, de vijf opties in één regel elk (techniek + verhaal) en je aanrader. |
| Keuze verwerken | als Jarno een letter kiest | Kopieer `kandidaten/NNN/<x>/` naar `edities/NNN/` (zonder notitie.txt), voeg de rij toe aan `gebruikt.md` (met techniek), commit en push naar main. Logboek: status "Gekozen: <x>", vinkje aan als hij ook akkoord gaf. Carousel = alle dia's van die optie op volgorde. Niet gekozen opties blijven in `kandidaten/` en mogen later terug als voorraad. |
| Plaatsen | ochtendtaak | Alleen edities in `edities/NNN/` met vinkje (of als het logboek op Zelfstandig staat). Staat er alleen `kandidaten/NNN/` en is er geen keuze: niets plaatsen, logboek "Geen keuze, niet geplaatst" (bij Zelfstandig: plaats de aanrader). Carousel (bij 2.0-opties: alle dia's op volgorde; bij een klassieke editie: cover + puzzel) via Windsor `instagram` → `create_carousel_post`, met de raw-URL's uit GitHub en `is_ai_generated: true`. |
| Oplossing | ochtendtaak, dag erna | Klassieke editie: plaats `03-oplossing.jpg` als story en als eerste reactie onder de post van gisteren: dader, plaats, bron met link. 2.0-optie (oplossing zit al in de carousel): alleen de reactie uit `oplossing-reactie.txt`. |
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
- Minder dan vijf uitgewerkte opties klaarzetten, of twee opties met dezelfde techniek (Jarno wil elke avond kiezen uit echte variatie, pittig niveau).
- Betalen, upgraden of een abonnement starten. Budget is €0.
- Jarno's naam, gezicht of persoonlijke accounts gebruiken of noemen.
- Een echte persoon of organisatie als dader neerzetten.
