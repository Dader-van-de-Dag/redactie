# Publiceren

Doel: van gekeurde editie naar Instagram, zonder kosten en zonder handwerk.

## Repo (GitHub, publiek, gratis)
Organisatie `Dader-van-de-Dag`, repo `redactie`:
```
edities/NNN/editie.json
edities/NNN/01-cover.jpg  02-puzzel.jpg  03-oplossing.jpg
voorraad.md        tijdloze verhalen voor stille dagen
gebruikt.md        plaatsen, plaatsnamen, daders (niet herhalen binnen 30 dagen)
schakelaars.json   nieuwe onderdelen aan of uit (zie SKILL.md, Schakelaars)
reels/wachtrij.json                       welke Reels klaarstaan en welke al geplaatst zijn
reels/NNN-x/reel.mp4  omslag.jpg          de Reel en zijn omslag (uit kandidaten/NNN/x)
reels/NNN-x/caption.txt  reactie.txt  keurblad.jpg  reel.json
cijfers/weken.csv  één regel per weekrapport (alleen met schakelaar weekrapport_meetpunten)
```
Afbeeldings-URL: `https://raw.githubusercontent.com/Dader-van-de-Dag/redactie/main/edities/NNN/01-cover.jpg`. Is de editie kort voor het plaatsen gewisseld (andere letter gekozen), gebruik dan de commit-SHA in plaats van `main` in de URL: `main` kan nog minuten de oude dia's geven. Controleer met WebFetch of de URL 200 geeft vóór je plaatst.

Een Reel heeft twee adressen, altijd met de commit-SHA: `https://raw.githubusercontent.com/Dader-van-de-Dag/redactie/<sha>/reels/NNN-x/reel.mp4` en `.../omslag.jpg`. `reelrij.py volgende <sha>` geeft ze kant-en-klaar.

## Instagram via Windsor (gratis plan, 1 account)
- Post: `execute_action` connector `instagram`, actie `create_carousel_post`, alle dia's uit `edities/NNN/` op volgorde (klassiek: cover, puzzel), caption, `is_ai_generated: true`. Haal eerst het actuele schema op met `list_actions`.
- Oplossing (2.0-editie: alleen de reactie, de oplossing zit al in de carousel): `create_story` met 03-oplossing.jpg en een reactie onder de post van gisteren.
- Reacties: comments-acties (antwoorden, verbergen).
- Reel (alleen met schakelaar `reels`): actie `create_video_post` met `video_url`, `cover_url`, `caption`, `share_to_feed: true`, `is_ai_generated: true`. De Reel staat meteen online; een concept bestaat niet. Daarna `create_comment` met de tekst uit `reactie.txt`. Alle stappen: SKILL.md, Reels.
- Alt-tekst (alleen met schakelaar `alt_tekst`): geef in `create_carousel_post` bij elke dia in `items[]` naast `image_url` ook `alt_text` mee, uit `edities/NNN/alt.json` (bestandsnaam → tekst, hooguit 1000 tekens). Heeft de editie geen `alt.json`, plaats dan zonder alt-tekst.
- Fout? Eén keer opnieuw. Tweede fout: logboek → Mislukt + foutmelding. Niet via een andere route posten zonder akkoord van de eigenaar.
- Cijfers voor Stand en Weekrapport: `get_data` op dezelfde connector; check velden met `get_fields`.

## Caption-sjabloon
```
De Krant van [Plaats] · Editie [NNN]
[1 zin teaser].

Swipe, puzzel, en zet je antwoord in de reacties: wie was 't en waar?
Bonus: welke echte plaats zit hierachter?
Oplossing morgen om 07:30.

Fictie, losjes naar echt nieuws. Gemaakt met AI.
#puzzel #breinbreker #whodunit #dagpuzzel #detective #nederland
```

## Bijschrift met schakelaar `bijschrift_zoekwoord`
De eerste regel is wat mensen in de feed en in de zoekfunctie zien. Daarom begint hij met het woord waarop mensen zo'n puzzel zoeken. `bouw` zet die regel als `zoekregel` in info.json, en de vijf hashtags als `hashtags`. Neem ze letterlijk over.
```
[zoekregel, bv. Dagpuzzel (spiegelpuzzel): Waar komt het licht eruit? Lukt het jou in 15 seconden?]
[1 of 2 zinnen teaser in de stem van de duif]

Zet je antwoord in de reacties. De oplossing staat op de volgende dia's (niet spieken).
Wie ken jij die dit niet in 15 tellen kan? Stuur 'm door.
Bonus: welke echte plaats is [Plaats]?

Dagpuzzel [NNN] · De Krant van [Plaats]. Fictie, losjes naar echt nieuws. Gemaakt met AI. Tekeningen: Twemoji (CC-BY 4.0).
[hashtags, bv. #dagpuzzel #puzzel #breinbreker #spiegelpuzzel #raadsel]
```
Het aantal tellen in de doorstuurvraag is dat van de laatste dia (bij een minuut: "binnen een minuut"). Bij Ooggetuige noemt de zoekregel de vraag niet, en jij ook niet in de teaser: dia 1 is alleen kijken, de vraag komt pas op dia 2. Keurt `mix.py keur` het bijschrift af, dan staat in de melding de regel die er letterlijk moet staan.

Het bijschrift van een Reel schrijft `reel.py` zelf, in dezelfde vorm.

## Weekrapport met schakelaar `weekrapport_meetpunten`
1. `python3 .claude/skills/dagkrant/scripts/meet.py --velden` geeft de velden. Haal ze op met `get_data` (connector `instagram`, account `detectiveduif`, laatste 30 dagen): één keer de velden per post en één keer de velden per dag. Bewaar de twee antwoorden als `posts.json` en `dagen.json` buiten de repo. De twee extra velden per post (profielbezoek en nieuwe volgers) mogen in dezelfde aanvraag mee: ze werken ook met een Reel erbij (getest op 28-12-2026).
2. `python3 .claude/skills/dagkrant/scripts/meet.py posts.json dagen.json --schrijf` geeft zeven vaste regels en zet de week in `cijfers/weken.csv`. Commit en push dat bestand. Kan de taak niet pushen: laat `--schrijf` weg en geef `--vorige-volgers N` mee uit het vorige rapport in het logboek.
3. Zet de regels letterlijk in het logboek. Zet eronder wat de proef van vorige week opleverde en één proef voor de komende week: verander één ding tegelijk, anders weet je niet wat werkte.
4. Staat er BESLISMOMENT in het rapport: leg de eigenaar de keuze voor en verander zelf niets.

De zeven regels: volgers, Reels (mediaan weergaven), blijven kijken (kijktijd en wie binnen drie tellen wegswipet), doorgestuurd, nieuwe ogen (weergaven van niet-volgers), van kijker naar volger, carrousels. Een mediaan is de middelste waarde: één uitschieter trekt hem niet scheef.

## Tijden
Klaarzetten 19:47 · plaatsen 07:27 (oplossing van gisteren + nieuwe editie) · reacties 12:00 en 20:30 · weekrapport zondag 18:00 · Reel 18:37 (alleen met schakelaar `reels`).
