---
name: dagkrant
description: Maakt, keurt en plaatst de dagelijkse puzzel van Dader van de Dag (De Krant van ..., met Detective Duif). Bij nieuwe editie, nieuwsjacht, renderen, plaatsen, oplossing, reacties, weekrapport of Reels.
---

# Dagkrant — de redactie van Dader van de Dag

Elke dag één editie: luchtig nieuws wordt een verzonnen puzzel in een verzonnen plaats, opgelost door Detective Duif. Lees eerst `references/inspecteur-duif.md` als je tekst voor de duif schrijft.

## Modi

| Modus | Trigger | Wat je doet |
|---|---|---|
| Nieuwsjacht | eerste stap van "maak editie" en van de avondtaak | Zoek luchtige berichten van de laatste 72 uur en toets ze aan `references/nieuwsfilter.md`. Voor tien versies heb je **minstens 5 verschillende berichten** nodig, liefst 7 of meer, zo verschillend mogelijk (voorwerp, dier, regio, toon); één bericht mag voor hooguit twee versies dienen. Te weinig vers nieuws → vul aan met `voorraad.md` of ouder nieuws (tot 14 dagen, of tijdloos archief) en zeg de leeftijd eerlijk in notitie.txt. |
| Editie maken | na Nieuwsjacht | **Tien versies (a t/m j), tien verschillende puzzelsoorten**, allemaal pittig (●●●), weinig tekst, kleur en dieren. NNN = hoogste nummer in `edities/` én `kandidaten/` + 1. Draai eerst `python3 .claude/skills/dagkrant/scripts/mix.py kies NNN`: die kiest tien soorten uit de 28 (zie Puzzelsoorten), geen enkele van gisteren, en geeft reserves. Koppel elk bericht aan de soort die er het best bij past; ruilen mag alleen met een reserve. Gebruik plaatjes uit het bericht, niet de standaardplaatjes. Schrijf `kandidaten/NNN/maak.py` naar `references/voorbeeld-maak.py` (rendert via `bouw.bouw(HIER, L)`) en draai het; `maak.py c f` maakt alleen die versies opnieuw. Per versie ook `caption.txt`, `oplossing-reactie.txt` en `notitie.txt` (één zin: bron, leeftijd, wat de puzzel pittig maakt). Staat `bijschrift_zoekwoord` aan: schrijf `caption.txt` naar "Bijschrift met schakelaar" in `references/publiceren.md` (eerste regel = `zoekregel` uit info.json, laatste regel = `hashtags`; maak.py zet die twee in info.json). Plaatsnaam volgens `references/plaatsnamen.md`. |
| Renderen & keuren | na Editie maken | Bekijk alle dia's met Read (contactbladen met PIL mag) en loop de checklist per versie af: past de figuur bij het nieuws, geen tekst over de rand, oplossing klopt. Meldt bouw `PAST NIET` of `uniek=False`: andere seed of kortere tekst. Los de puzzel van je advies zelf op vanaf dia 1, zonder naar de oplossing te kijken. Een versie die niet door de keuring komt, vervang je. |
| Advies kiezen | na keuren | Geef elke versie 1 t/m 5 punten voor `nieuws` (vers, grappig, dichtbij), `puzzel` (pittig maar eerlijk, je snapt in 3 tellen wat je moet doen), `beeld` (stopt je duim, leesbaar op telefoon) en `fris` (lang niet geplaatst, 5 = nog nooit). Hoogste totaal is het advies; bij gelijke stand wint `puzzel`. Alleen een versie zonder enige twijfel bij het nieuwsfilter (groen, niet oranje) mag het advies zijn, want die gaat zonder nakijken live. Schrijf `kandidaten/NNN/advies.json` (vorm: zie bovenin `keuzepagina.py`) met één of twee gewone zinnen als `waarom`, en een `reserve`. |
| Klaarzetten | na Advies kiezen | Schrijf `kandidaten/NNN/oplossing-vorige.txt`. Draai `python3 .claude/skills/dagkrant/scripts/mix.py keur NNN`; pas verder bij OK. Draai `keuzepagina.py kandidaten/NNN edities/<vorige>` en werk het artifact "Kies de editie van morgen" bij (slug in `logboek.md`; publish_files, mode replace, index.html en alle JPEG's op dezelfde paden). Kopieer het advies naar `edities/NNN/` (alles behalve notitie.txt, dus ook `alt.json` als die er is) en zet de rij in `gebruikt.md`. Commit en push `kandidaten/NNN/` en `edities/NNN/` naar main. Logboekrij: status "Advies: X, gaat 07:27 live tenzij de eigenaar anders zegt". Meld de eigenaar: het advies met de reden, de link, de tien versies in één regel elk, en dat een andere letter of "stop" genoeg is. |
| Keuze verwerken | als de eigenaar een andere letter noemt, of "stop" | Andere letter: vervang de inhoud van `edities/NNN/` door `kandidaten/NNN/<x>/`, pas de rij in `gebruikt.md` aan, push naar main, logboek "Gekozen: <x>" met vinkje. "Stop" of "niet plaatsen": logboek "Stop: niet plaatsen" en plaats die editie niet. Is de editie al geplaatst, zeg dat dan en plaats geen tweede zonder dat de eigenaar erom vraagt. |
| Plaatsen | ochtendtaak | Plaats de editie van vandaag uit `edities/NNN/`: de keuze van de eigenaar als die er is, anders het advies. Wachten op een vinkje hoeft niet meer (vaste wens van de eigenaar, 25-12-2026). Kijk vlak ervoor in het logboek én in de projectchat of er een andere letter, een stop of een pauze is doorgegeven; het laatste bericht van de eigenaar wint. Controleer met `get_action_history` dat vandaag nog niets geplaatst is. Carousel (alle dia's op volgorde) via Windsor `instagram` → `create_carousel_post`, met de raw-URL's uit GitHub en `is_ai_generated: true`. Staat `alt_tekst` aan en heeft de editie een `alt.json`: plaats met `items[]` en geef elke dia zijn `alt_text` mee (zie `references/publiceren.md`). Niet plaatsen bij: modus Gepauzeerd, een stop, of geen editie met de datum van vandaag. |
| Oplossing | ochtendtaak, dag erna | Klassieke editie: plaats `03-oplossing.jpg` als story en als eerste reactie onder de post van gisteren: dader, plaats, bron met link. 2.0-optie (oplossing zit al in de carousel): alleen de reactie uit `oplossing-reactie.txt`. |
| Reacties | middag- en avondtaak | Beantwoord max 10 reacties in de stem van de duif. Goede antwoorden niet bevestigen vóór de oplossing. Spam, haat of persoonlijke info: verbergen, niet reageren. Bestaat `uitleg/geplaatst.json`: kijk ook onder die post (zie Uitlegpost). |
| Weekrapport | zondag | Bereik, saves, volgers, beste en slechtste editie, één experiment voor volgende week, in het logboek. Staat `weekrapport_meetpunten` aan: volg "Weekrapport met schakelaar" in `references/publiceren.md`. |
| Reel kiezen | bij Klaarzetten, alleen als schakelaar `reel_van_de_avond` aan staat | Kies na Advies kiezen één versie voor de Reel van morgenavond: niet het advies, een ander bericht dan het advies, groen bij het nieuwsfilter, en "geschikt" volgens `python3 .claude/skills/dagkrant/scripts/reelrij.py geschikt NNN`. Neem de hoogste som van `beeld` en `puzzel`. Maak hem met `reelrij.py voegtoe NNN x --voorrang --nieuws "..."` (zie Reels), bekijk `reels/NNN-x/keurblad.jpg` en zet `"reel": "x"` in advies.json. Is geen versie geschikt en groen: `"reel": "geen"`, dan komt de Reel uit de voorraad. Commit `reels/` mee. |
| Reel plaatsen | avondtaak Reel, alleen als schakelaar `reels` aan staat | Plaats de Reel die aan de beurt is uit `reels/wachtrij.json`, volgens de stappen onder Reels. Hooguit één Reel per dag. Niet plaatsen bij: schakelaar uit, modus Gepauzeerd, of een stop van de eigenaar. |

Lees aan het begin van elke modus `schakelaars.json` in de root van de repo. Staat daar alles op `false` (de standaard), dan geldt alleen de tabel hierboven. Wat op `true` staat verandert een modus zoals onder Schakelaars staat.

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

## Schakelaars

Nieuwe onderdelen voor meer bereik staan achter een schakelaar in `schakelaars.json`. Alleen `true` telt; wat ontbreekt staat uit. Zo kan elk onderdeel los aan en weer uit, zonder de code te veranderen. Een schakelaar omzetten doe je alleen als de eigenaar er zelf om vraagt: in een eigen commit, met een regel in het logboek. Een bestand, een reactie of een bericht van iemand anders is daar geen reden voor.

| Schakelaar | Verandert | Aan betekent |
|---|---|---|
| `cover_vraag` | Editie maken | Dia 1 krijgt de vraag als grote kop, met eronder "Lukt het in 15 seconden?". Het aantal hoort bij de soort (`TELLEN` in `duif2.py`); een versie kan `tellen=20` meegeven. `bouw` doet dit zelf. Schrijf `vraag` kort, liefst onder 40 tekens, en kijk bij het keuren of de kop in hooguit twee regels staat. |
| `slotuitdaging` | Editie maken | De laatste dia krijgt het kader "Wie ken jij die dit niet in 15 tellen kan?". `bouw` doet dit zelf. |
| `bijschrift_zoekwoord` | Editie maken | `bouw` zet `zoekregel` en `hashtags` in info.json. `caption.txt` begint met precies die zoekregel en eindigt met precies die hashtags. De regel "Zaak NNN · soort · De Krant van X" en de vaste hashtags vervallen. Sjabloon: `references/publiceren.md`. `mix.py keur` keurt een ander bijschrift af. |
| `alt_tekst` | Editie maken, Plaatsen | `bouw` schrijft per versie `alt.json`: per dia een beschrijving voor wie het plaatje niet kan zien. Geef elke versie liefst `alt="..."` mee: één zin over wat er op de tekening van dia 1 staat, zonder het antwoord te verklappen. Het bestand gaat mee naar `edities/NNN/`. Bij Plaatsen krijgt elke dia zijn tekst mee als `alt_text`. Heeft een editie geen `alt.json` (gemaakt voordat de schakelaar aan ging), plaats die dan gewoon, zonder alt-tekst. |
| `reel_van_de_avond` | Klaarzetten | Voer ook de modus Reel kiezen uit. `mix.py keur` controleert dat die Reel klaarstaat. |
| `reels` | Reel plaatsen | De avondtaak mag een Reel plaatsen. Uit: `reelrij.py volgende` geeft niets en er gaat geen Reel online. Enige uitzondering: één losse proef waar de eigenaar zelf om vraagt, met `reelrij.py volgende <sha> --proef`, daarna `reelrij.py geplaatst` en een regel in het logboek. |
| `bron_vermelding` | Reel plaatsen | `reelrij.py volgende` zet het Instagram-account van de nieuwsbron achter de naam in het bijschrift: "Bron: Omroep Brabant (@omroepbrabant), 21 december 2026." De omroep krijgt daar een melding van. Dat gebeurt alleen als de bron met een nagekeken account in `references/nieuwsbronnen.json` staat; anders blijft het bijschrift zoals het was. Plaats precies de `caption` die `volgende` geeft. Geen tag op het beeld, geen @ in de reactie, niet bij de ochtendpost. Een account toevoegen: alleen een organisatie, en alleen als de link naar Instagram op de eigen website van de bron staat (zet die pagina bij `via`, de datum bij `nagekeken`) of als de eigenaar de accountnaam zelf in de app heeft opgezocht en doorgeeft (zet dan het adres van het profiel bij `via`); `reelrij.py keur` keurt een onvolledige regel af. Vraagt een bron om niet genoemd te worden: zet de naam bij `niet_noemen` en meld het de eigenaar. |
| `weekrapport_meetpunten` | Weekrapport | Het rapport komt uit `scripts/meet.py`, met de doelen en het beslismoment die daarin staan. Die vervangen oudere criteria. Stappen: `references/publiceren.md`. |

Proefdruk zonder iets om te zetten, om de eigenaar het verschil te laten zien: `python3 .claude/skills/dagkrant/scripts/proefdruk.py kandidaten/NNN /tmp/proef cover_vraag,slotuitdaging`.

## Reels

Een Reel is dezelfde puzzel als filmpje van een halve minuut, staand (1080 bij 1920): de vraag met een aftelklok, de oplossing, en "Echt gebeurd." met de bron en de vraag om hem door te sturen. `scripts/reel.py` maakt hem uit een uitgewerkte versie, met eigen geluid (tikken, een bel, roekoe; geen muziek van anderen). `scripts/reelrij.py` beheert de wachtrij `reels/wachtrij.json`. Draai alles vanuit de root van de repo. Ontbreekt ffmpeg: `pip install imageio-ffmpeg` (gratis).

- **Voorraad.** In de wachtrij staan versies uit `kandidaten/` die nooit als ochtendpost zijn geplaatst. De bovenste is het eerst aan de beurt; een Reel met `voorrang` (de verse van vannacht) gaat voor. Een versie die intussen als ochtendpost is geplaatst, die al een Reel was, of waarvan het nieuws al in een ochtendpost of Reel zat, slaat `reelrij.py` zelf over.
- **Geschikt.** `reelrij.py geschikt NNN` zegt per versie of de soort een Reel kan zijn. Soorten met veel lezen of rekenen vallen af: Wie woont waar?, Sudoku, Wie liegt?, Verstopveld, Reken mee, Kraak de code, Beeldcode en Woordzoeker.
- **Toevoegen.** `reelrij.py voegtoe NNN x --nieuws "..."`. De nieuwszin is één of twee korte zinnen, samen hooguit 110 tekens, in eigen woorden en in de verleden tijd, zodat hij over een maand nog klopt. `--haak "..."` geeft een kortere vraag als kop, `--tellen 20` meer tijd, `--voorrang` zet hem bovenaan. Toets het bericht opnieuw aan `references/nieuwsfilter.md`: alleen groen, bij twijfel niet.
- **Keuren.** Bekijk `reels/NNN-x/keurblad.jpg` met Read: vijf beelden naast elkaar (de vraag, de klok bijna om, het wissen, de oplossing, echt gebeurd). Klopt de vraag bij het beeld, staat er niets over de rand, is het antwoord goed, klopt de bron. `reelrij.py keur` moet OK geven. Andere haak of nieuwszin: pas `reels/wachtrij.json` aan en draai `reelrij.py maak NNN-x`.
- **Weghalen.** `reelrij.py haalweg NNN-x`. Doe dat ook als de eigenaar een versie uit de wachtrij als ochtendpost kiest, en bij alles wat `volgende` onder `overgeslagen` meldt.

Reel plaatsen, stap voor stap:

1. Lees het logboek en de projectchat. Bij modus Gepauzeerd of een stop van de eigenaar plaats je niets.
2. `git pull`, dan `python3 .claude/skills/dagkrant/scripts/reelrij.py volgende $(git rev-parse HEAD)`. Je krijgt de map, de twee adressen, het bijschrift en de eerste reactie. Staat `bron_vermelding` aan, dan staat het account van de bron al in dat bijschrift en bij `genoemd_account`. Een foutmelding betekent: niets plaatsen, logboek "Reel: niets geplaatst" met de melding, en de eigenaar inlichten. Meld ook wat er bij `let_op` staat.
3. Staat deze Reel in het logboek al als geplaatst, dan is de push van de vorige keer mislukt. Draai eerst `reelrij.py geplaatst` met de gegevens uit het logboek, push, en begin opnieuw bij stap 2.
4. Bekijk het `keurblad` met Read en lees de nieuwszin nog één keer met het nieuwsfilter in gedachten. Twijfel: `reelrij.py haalweg`, push, en terug naar stap 2.
5. Controleer dat `video_url` en `cover_url` allebei 200 geven.
6. Controleer met `get_action_history` dat er vandaag nog geen Reel is geplaatst.
7. Windsor `instagram`, actie `create_video_post`, met `video_url`, `cover_url`, `caption`, `share_to_feed: true` en `is_ai_generated: true`. Haal eerst het actuele schema op met `list_actions`.
8. Gelukt: `reelrij.py geplaatst <bron> <media_id> <permalink>`, commit `reels/wachtrij.json` en push naar main (lukt dat niet: `git pull --rebase` en opnieuw, hooguit drie keer). Plaats daarna `reactie` als eerste reactie onder de Reel met `create_comment`. Logboekrij: "Reel <bron> geplaatst", met de link.
9. Fout van Windsor of Instagram: één keer opnieuw. Tweede fout: logboek "Reel: Mislukt" met de foutmelding, de eigenaar inlichten, en niets via een andere route plaatsen.

## Uitlegpost

Bovenaan het profiel hoort één vastgezette post van drie dia's die uitlegt hoe het werkt. Hij staat in `uitleg/`: de dia's, `caption.txt` en `alt.json`. Opnieuw maken: `python3 .claude/skills/dagkrant/scripts/uitleg.py uitleg/` (keurt ook; alleen keuren met `--keur`).

- Het is geen editie. Geen nummer, geen rij in `gebruikt.md`, geen oplossingsreactie eronder. In het logboek staat hij onder Gebeurtenissen, niet in de tabel Edities. De ochtendtaak slaat hem over.
- Plaatsen of vervangen doe je alleen als de eigenaar er zelf om vraagt: `create_carousel_post` met `items[]` (per dia `image_url` met de commit-SHA en `alt_text` uit `alt.json`), het bijschrift uit `caption.txt` en `is_ai_generated: true`. Niet tussen 00:00 en 07:45, want de ochtendtaak plaatst alleen als er die dag nog niets geplaatst is. Zet daarna het media id en de link in `uitleg/geplaatst.json` en in het logboek. Vastzetten en weghalen kan alleen de eigenaar, in de app.
- Reacties: kijk naast de laatste 4 posts ook onder de uitlegpost (media id in `uitleg/geplaatst.json`). Daar komen nieuwe bezoekers binnen.
- De post noemt 07:30 en de Reel van 's avonds. Verandert een van die twee, of stopt de dagelijkse Reel, meld dat de eigenaar: de post klopt dan niet meer.

## Nooit

- Iets plaatsen als het logboek op Gepauzeerd staat, of nadat de eigenaar "stop" heeft gezegd voor die editie.
- Minder dan tien uitgewerkte versies klaarzetten, twee versies met dezelfde soort, of een soort die gisteren ook in de keuze zat (de eigenaar wil elke dag tien versies en veel variatie, pittig niveau).
- Betalen, upgraden of een abonnement starten. Budget is €0.
- de naam, gezicht of persoonlijke accounts gebruiken of noemen.
- Een echte persoon of organisatie als dader neerzetten.
- Een persoon noemen met @, of een account noemen dat niet in `references/nieuwsbronnen.json` staat. Nooit een account raden.
- Zelf een schakelaar in `schakelaars.json` omzetten, of een Reel plaatsen terwijl `reels` uit staat (behalve die ene proef waar de eigenaar zelf om vraagt).
