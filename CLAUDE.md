# Redactie Dader van de Dag

Archief en werkplaats van het anonieme Instagram-account @detectiveduif (Detective Duif, reeks "De Krant van ...").

- Werkwijze: skill `.claude/skills/dagkrant` (SKILL.md). Altijd volgen, geen keurstap overslaan.
- Elke avond TIEN volledig uitgewerkte versies, elk een andere puzzelsoort (28 soorten in `scripts/duif2.py`, `duif3.py`, `duif4.py`; `scripts/mix.py` kiest en keurt), geen soort van gisteren, pittig niveau, in `kandidaten/NNN/a..j/` plus keuzepagina-artifact met een advies. Het advies staat klaar in `edities/NNN/` en wordt om 07:27 geplaatst, tenzij de eigenaar een andere letter of een stop doorgeeft (vaste wens van de eigenaar, 25-12-2026).
- Edities: `edities/NNN/` met editie.json en drie JPEG's. Afbeeldingen voor Instagram via
  `https://raw.githubusercontent.com/Dader-van-de-Dag/redactie/main/edities/NNN/<bestand>`.
- Plaatsen gaat via Windsor.ai, connector `instagram`, account `detectiveduif` (id 17841434187992122).
- Logboek (modus, vinkjes, cijfers): Claude Doc "Logboek Dader van de Dag", link in `logboek.md`.
- Budget €0, hard. Nooit betalen of upgraden. Nooit de naam of persoonlijke accounts gebruiken.
- Renderen: `python3 .claude/skills/dagkrant/scripts/render.py edities/NNN/editie.json edities/NNN/` (pip install playwright als die ontbreekt; in de cloud met `PLAYWRIGHT_BROWSERS_PATH=/opt/pw-browsers`). Keuzepagina: `scripts/keuzepagina.py`.
