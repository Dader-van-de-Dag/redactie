---
name: dagkrant
description: Maakt, keurt en plaatst de dagelijkse puzzel van Dader van de Dag (De Krant van ..., met Detective Duif). Bij nieuwe editie, nieuwsjacht, renderen, plaatsen, oplossing, reacties of weekrapport.
---

# Dagkrant — de redactie van Dader van de Dag

Elke dag één editie: luchtig nieuws wordt een verzonnen puzzel in een verzonnen plaats, opgelost door Detective Duif. Lees eerst `references/inspecteur-duif.md` als je tekst voor de duif schrijft.

## Modi

| Modus | Trigger | Wat je doet |
|---|---|---|
| Nieuwsjacht | eerste stap van "maak editie" en van de avondtaak | Zoek luchtige berichten van de laatste 72 uur en toets ze aan `references/nieuwsfilter.md`. Voor tien versies heb je **minstens 5 verschillende berichten** nodig, liefst 7 of meer, zo verschillend mogelijk (voorwerp, dier, regio, toon); één bericht mag voor hooguit twee versies dienen. Te weinig vers nieuws → vul aan met `voorraad.md` of ouder nieuws (tot 14 dagen, of tijdloos archief) en zeg de leeftijd eerlijk in notitie.txt. |
| Editie maken | na Nieuwsjacht | **Tien versies (a t/m j), tien verschillende puzzelsoorten**, allemaal pittig (●●●), weinig tekst, kleur en dieren. NNN = hoogste nummer in `edities/` én `kandidaten/` + 1. Draai eerst `python3 .claude/skills/dagkrant/scripts/mix.py kies NNN`: die kiest tien soorten uit de 28 (zie Puzzelsoorten), geen enkele van gisteren, en geeft reserves. Koppel elk bericht aan de soort die er het best bij past; ruilen mag alleen met een reserve. Gebruik plaatjes uit het bericht, niet de standaardplaatjes. Schrijf `kandidaten/NNN/maak.py` naar `references/voorbeeld-maak.py` (rendert via `bouw.bouw(HIER, L)`) en draai het; `maak.py c f` maakt alleen die versies opnieuw. Per versie ook `caption.txt`, `oplossing-reactie.txt` en `notitie.txt` (één zin: bron, leeftijd, wat de puzzel pittig maakt). Plaatsnaam volgens `references/plaatsnamen.md`. |
| Renderen & keuren | na Editie maken | Bekijk alle dia's met Read (contactbladen met PIL mag) en loop de checklist per versie af: past de figuur bij het nieuws, geen tekst over de rand, oplossing klopt. Meldt bouw `PAST NIET` of `uniek=False`: andere seed of kortere tekst. Los de puzzel van je advies zelf op vanaf dia 1, zonder naar de oplossing te kijken. Een versie die niet door de keuring komt, vervang je. |
| Advies kiezen | na keuren | Geef elke versie 1 t/m 5 punten voor `nieuws` (vers, grappig, dichtbij), `puzzel` (pittig maar eerlijk, je snapt in 3 tellen wat je moet doen), `beeld` (stopt je duim, leesbaar op telefoon) en `fris` (lang niet geplaatst, 5 = nog nooit). Hoogste totaal is het advies; bij gelijke stand wint `puzzel`. Alleen een versie zonder enige twijfel bij het nieuwsfilter (groen, niet oranje) mag het advies zijn, want die gaat zonder nakijken live. Schrijf `kandidaten/NNN/advies.json` (vorm: zie bovenin `keuzepagina.py`) met één of twee gewone zinnen als `waarom`, en een `reserve`. |
| Klaarzetten | na Advies kiezen | Schrijf `kandidaten/NNN/oplossing-vorige.txt`. Draai `python3 .claude/skills/dagkrant/scripts/mix.py keur NNN`; pas verder bij OK. Draai `keuzepagina.py kandidaten/NNN edities/<vorige>` en werk het artifact "Kies de editie van morgen" bij (slug in `logboek.md`; publish_files, mode replace, index.html en alle JPEG's op dezelfde paden). Kopieer het advies naar `edities/NNN/` (zonder notitie.txt) en zet de rij in `gebruikt.md`. Commit en push `kandidaten/NNN/` en `edities/NNN/` naar main. Logboekrij: status "Advies: X, gaat 07:27 live tenzij de eigenaar anders zegt". Meld de eigenaar: het advies met de reden, de link, de tien versies in één regel elk, en dat een andere letter of "stop" genoeg is. |
| Keuze verwerken | als de eigenaar een andere letter noemt, of "stop" | Andere letter: vervang de inhoud van `edities/NNN/` door `kandidaten/NNN/<x>/`, pas de rij in `gebruikt.md` aan, push naar main, logboek "Gekozen: <x>" met vinkje. "Stop" of "niet plaatsen": logboek "Stop: niet plaatsen" en plaats die editie niet. Is de editie al geplaatst, zeg dat dan en plaats geen tweede zonder dat de eigenaar erom vraagt. |
| Plaatsen | ochtendtaak | Plaats de editie van vandaag uit `edities/NNN/`: de keuze van de eigenaar als die er is, anders het advies. Wachten op een vinkje hoeft niet meer (vaste wens van de eigenaar, 25-12-2026). Kijk vlak ervoor in het logboek én in de projectchat of er een andere letter, een stop of een pauze is doorgegeven; het laatste bericht van de eigenaar wint. Controleer met `get_action_history` dat vandaag nog niets geplaatst is. Carousel (alle dia's op volgorde) via Windsor `instagram` → `create_carousel_post`, met de raw-URL's uit GitHub en `is_ai_generated: true`. Niet plaatsen bij: modus Gepauzeerd, een stop, of geen editie met de datum van vandaag. |
| Oplossing | ochtendtaak, dag erna | Klassieke editie: plaats `03-oplossing.jpg` als story en als eerste reactie onder de post van gisteren: dader, plaats, bron met link. 2.0-optie (oplossing zit al in de carousel): alleen de reactie uit `oplossing-reactie.txt`. |
| Reacties | middag- en avondtaak | Beantwoord max 10 reacties in de stem van de duif. Goede antwoorden niet bevestigen vóór de oplossing. Spam, haat of persoonlijke info: verbergen, niet reageren. |
| Weekrapport | zondag | Bereik, saves, volgers, beste en slechtste editie, één experiment voor volgende week, in het logboek. |

## Puzzelsoorten (28)

| Familie | Soorten |
|---|---|
| Kijken | Zoek 'm, Eén is anders, Verschillen, Ooggetuige, Schaduwspel, Welk stukje past?, Tel mee |
| Logica | Wie was het? (`zwaar=True`), Wie woont waar?, Sudoku, Wie liegt?, Verstopveld |
| Route | Doolhof, Volg de draad, Kaats de straal, Spring mee |
| Rekenen | Reken mee, Weegschaal, Lucifers |
| Taal | Kraak de code, Beeldcode, Rebus, Woordzoeker |
| Ruimte | Kubus, Gedraaid, Onderop, Patroon |
| Weten | Echt of nep? (alleen zondag) |

Functie en "past bij welk nieuws" per soort: `SOORTEN` in `scripts/mix.py`. Code: `duif2.py`, `duif3.py` en `duif4.py` (twaalf nieuwe, 25-12-2026). Zware varianten van oudere soorten: `schaduw6` en `bokken` in `kandidaten/009/maak.py`, `verschillen` in `008` en `010`, `kubus` en `beeldcode` in `010`. Geef in info.json de naam precies zoals hierboven. Een nieuwe soort bedacht? Bouw hem met een eigen controle op precies één antwoord en zet hem in `SOORTEN`. Ook binnen een soort varieert elke keer iets zichtbaars: plaatjes, kleur, decor.

Let op bij Rebus: de computer controleert de letters, niet of een plaatje maar één naam heeft. Neem alleen plaatjes die iedereen hetzelfde noemt. Tel mee: kies lookalikes die je op telefoonformaat nog kunt onderscheiden.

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

- Iets plaatsen als het logboek op Gepauzeerd staat, of nadat de eigenaar "stop" heeft gezegd voor die editie.
- Minder dan tien uitgewerkte versies klaarzetten, twee versies met dezelfde soort, of een soort die gisteren ook in de keuze zat (de eigenaar wil elke dag tien versies en veel variatie, pittig niveau).
- Betalen, upgraden of een abonnement starten. Budget is €0.
- de naam, gezicht of persoonlijke accounts gebruiken of noemen.
- Een echte persoon of organisatie als dader neerzetten.
