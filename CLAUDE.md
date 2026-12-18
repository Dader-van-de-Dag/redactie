# Redactie Dader van de Dag

Archief en werkplaats van het anonieme Instagram-account @detectiveduif (Detective Duif, reeks "De Krant van ...").

- Werkwijze: skill `.claude/skills/dagkrant` (SKILL.md). Altijd volgen, geen keurstap overslaan.
- Elke avond VIJF volledig uitgewerkte opties, elk een andere speurtechniek (Detective Duif 2.0, `scripts/duif2.py`, zwaarste niveau), in `kandidaten/NNN/a..e/` plus keuzepagina-artifact; Jarno kiest, de gekozen optie gaat naar `edities/NNN/`.
- Edities: `edities/NNN/` met editie.json en drie JPEG's. Afbeeldingen voor Instagram via
  `https://raw.githubusercontent.com/Dader-van-de-Dag/redactie/main/edities/NNN/<bestand>`.
- Plaatsen gaat via Windsor.ai, connector `instagram`, account `detectiveduif` (id 17841434187992122).
- Logboek (modus, vinkjes, cijfers): Claude Doc "Logboek Dader van de Dag", link in `logboek.md`.
- Budget €0, hard. Nooit betalen of upgraden. Nooit Jarno's naam of persoonlijke accounts gebruiken.
- Renderen: `python3 .claude/skills/dagkrant/scripts/render.py edities/NNN/editie.json edities/NNN/` (pip install playwright als die ontbreekt; in de cloud met `PLAYWRIGHT_BROWSERS_PATH=/opt/pw-browsers`). Keuzepagina: `scripts/keuzepagina.py`.
