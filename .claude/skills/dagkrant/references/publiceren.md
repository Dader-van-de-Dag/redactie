# Publiceren

Doel: van gekeurde editie naar Instagram, zonder kosten en zonder handwerk.

## Repo (GitHub, publiek, gratis)
Organisatie `Dader-van-de-Dag`, repo `redactie`:
```
edities/NNN/editie.json
edities/NNN/01-cover.jpg  02-puzzel.jpg  03-oplossing.jpg
voorraad.md        tijdloze verhalen voor stille dagen
gebruikt.md        plaatsen, plaatsnamen, daders (niet herhalen binnen 30 dagen)
```
Afbeeldings-URL: `https://raw.githubusercontent.com/Dader-van-de-Dag/redactie/main/edities/NNN/01-cover.jpg`. Controleer met WebFetch of de URL 200 geeft vóór je plaatst.

## Instagram via Windsor (gratis plan, 1 account)
- Post: `execute_action` connector `instagram`, actie `create_carousel_post`, afbeeldingen [cover, puzzel], caption, `is_ai_generated: true`. Haal eerst het actuele schema op met `list_actions`.
- Oplossing: `create_story` met 03-oplossing.jpg en een reactie onder de post van gisteren.
- Reacties: comments-acties (antwoorden, verbergen).
- Fout? Eén keer opnieuw. Tweede fout: logboek → Mislukt + foutmelding. Niet via een andere route posten zonder akkoord van Jarno.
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

## Tijden
Klaarzetten 20:00 · plaatsen 07:30 (oplossing van gisteren + nieuwe editie) · reacties 12:00 en 20:30 · weekrapport zondag 18:00.
