import asyncio, sys
import duif2 as d
ZW = dict(kr=(4, 6), ys=[d.SH - 178, 470, 330, 196], hoek=20)
def weken():
    A, B = [], []
    def z(L, **k): L.append(k)
    z(A, nr=201, dag=0, techniek="Zoek 'm", sterk=2, plaats="Huppelston", kop="Kangoeroe in de wijk", vraag="Waar zit de kangoeroe?", ballon="Roekoe. Ik zie 'm al.", ballon2="Roekoe. Tussen de bomen!", vraag2="Daar zit hij.",
      maak=lambda o: d.zoek(21, lijkt=("1f407", "1f43f", "1f415", "1f98c", "1f410"), zicht=(.30, .50), opl=o), held="1f998",
      echt_plaats="Houston (VS)", nieuws="Een losgebroken kangoeroe hupte door een woonwijk bij Houston. Hij heet Jack.", bron="UPI, 11 december 2026")
    z(A, nr=202, dag=1, techniek="Eén is anders", sterk=2, plaats="Eendattle", kop="12.209 badeendjes", vraag="Welk eendje zwemt verkeerd?", ballon="Roekoe. Eentje spoort niet.", ballon2="Roekoe. Tegen de stroom in.", vraag2="Deze kijkt de andere kant op.",
      maak=lambda o: d.anders(8, kol=6, rij=7, opl=o), held="svg:" + d.EEND, echt_plaats="Seattle (VS)", nieuws="Een vrouw uit Seattle heeft 12.209 badeendjes verzameld.", bron="UPI, 16 december 2026")
    z(A, nr=203, dag=2, techniek="Volg de draad", sterk=3, plaats="Lichtaska", kop="Eland vol lampjes", vraag="Welk snoer zit aan de eland?", ballon="Roekoe. Volg het snoer.", ballon2="Roekoe. Vier keer gekruist!",
      maak=lambda o: d.draad(9, opl=o, spook="1face", **ZW), held="1face", echt_plaats="Alaska (VS)", nieuws="Twee vechtende elanden raakten verstrikt in kerstverlichting.", bron="UPI, 16 december 2026")
    z(A, nr=204, dag=3, techniek="Verschillen", sterk=2, plaats="Kribvorst", kop="Kindje kwijt", vraag="Zoek de 5 verschillen.", ballon="Roekoe. Eén is de zaak.", ballon2="Roekoe. De kribbe is leeg!", vraag2="Dit is er veranderd.",
      maak=lambda o: d.verschil(6, opl=o, aantal=5), held="1f476", echt_plaats="Groot-Vorst (België)", nieuws="Uit de kerststal op de markt van Groot-Vorst is het kindje Jezus gestolen.", bron="VRT NWS, 13 december 2026")
    z(A, nr=205, dag=4, techniek="Wie was het?", sterk=2, plaats="Pakketana", kop="Pakje gepikt", vraag="Wie pakte het pakje?", ballon="Roekoe. Streep weg wie niet past.",
      maak=lambda o: d.wie(4, opl=o), held="1f4e6", echt_plaats="Santa Ana (VS)", nieuws="Een coyote stal een pakketje van de stoep voor een huis in Californië.", bron="UPI, 9 december 2026")
    z(A, nr=206, dag=5, techniek="Kraak de code", sterk=3, plaats="Kaartsga", kop="Kaart zonder afzender", vraag="Van wie is de kaart?", ballon="Roekoe. Gebruik de sleutel.", ballon2="Roekoe. Het was de buurman!", vraag2="B-U-U-R-M-A-N.",
      maak=lambda o: d.code(2, woord="BUURMAN", afleiders="OKS", opl=o), held="1f48c", echt_plaats="Sint Nicolaasga (Friesland)", nieuws="Het dorp krijgt al acht jaar een kerstkaart van een stel dat niemand kent.", bron="Hart van Nederland, 11 december 2026")
    z(A, nr=207, dag=6, techniek="Echt of nep?", sterk=1, plaats="Zondag", kop="Echt of verzonnen?", vraag="Welke kop heb ik verzonnen?", soort="week", ballon="Roekoe. Twee ken je al.",
      maak=lambda o: d.koppen3(1, [("1f998", "Kangoeroe hupt door woonwijk"), ("1face", "Elanden vast in kerstlampjes")], ("1f427", "Pinguïn lift mee naar het strand"), opl=o),
      dagen=[("ma", "Houston: kangoeroe in de wijk"), ("di", "Seattle: 12.209 badeendjes"), ("wo", "Alaska: eland vol lampjes"), ("do", "Groot-Vorst: kindje kwijt"), ("vr", "Santa Ana: coyote pikt pakje"), ("za", "Sint Nicolaasga: de kerstkaart")])
    z(B, nr=208, dag=0, techniek="Zoek 'm", sterk=2, plaats="Paardsel", kop="Vijf paarden los", vraag="Waar staat het paard?", ballon="Roekoe. Ik zie 'm al.", ballon2="Roekoe. Tussen de bomen!", vraag2="Daar staat het.",
      maak=lambda o: d.zoek(34, doel="1f40e", lijkt=("1f98c", "1f410", "1f415", "1f402", "1facf"), zicht=(.30, .50), opl=o), held="1f40e",
      echt_plaats="Beersel (België)", nieuws="Vijf losgebroken paarden liepen door Beersel tot op de Brusselse Ring.", bron="VRT NWS, 13 december 2026")
    z(B, nr=209, dag=1, techniek="Schaduwspel", sterk=2, plaats="Dinoblaine", kop="Dino langs de weg", vraag="Welke schaduw is van de dino?", ballon="Roekoe. Let op kop en staart.", ballon2="Roekoe. Geen hoed, wel een staart!",
      maak=lambda o: d.schaduw(5, opl=o), held="1f996", echt_plaats="Blaine (VS)", nieuws="De gestolen dino van een tankstation stond later gewoon langs de weg.", bron="UPI, 7 december 2026")
    z(B, nr=210, dag=2, techniek="Volg de draad", sterk=3, plaats="Rendinnen", kop="Lichtrendier ontvoerd", vraag="Welke draad liep naar het rendier?", ballon="Roekoe. Volg de draad.", ballon2="Roekoe. Stekker eruit, rendier weg.",
      maak=lambda o: d.draad(12, opl=o, **ZW), held="1f98c", echt_plaats="Schinnen (Limburg)", nieuws="Uit een voortuin in Schinnen is een verlicht rendier gestolen.", bron="ZO-NWS, 9 december 2026")
    z(B, nr=211, dag=3, techniek="Ooggetuige", sterk=2, plaats="Santavidence", kop="Reuzenkerstman weg", soort="getuige", seed=9, held="1f385",
      echt_plaats="East Providence (VS)", nieuws="Bij een restaurant is een opblaaskerstman van bijna vier meter gestolen.", bron="NBC 10, 14 december 2026")
    z(B, nr=212, dag=4, techniek="Wie was het?", sterk=2, plaats="Beeldbeek", kop="Sokkels leeg", vraag="Wie nam het beeld mee?", ballon="Roekoe. Streep weg wie niet past.",
      maak=lambda o: d.wie(11, opl=o, dader_kop="1f99d"), held="1f5ff", echt_plaats="Schaarbeek (België)", nieuws="In Schaarbeek zijn standbeelden gestolen. De gemeente vraagt giften voor nieuwe.", bron="VRT NWS, 16 december 2026")
    z(B, nr=213, dag=5, techniek="Kraak de code", sterk=3, plaats="Pudbritannië", kop="Pudding van 1974", vraag="Van wie komt de pudding?", ballon="Roekoe. Gebruik de sleutel.", ballon2="Roekoe. Van overoma!", vraag2="O-V-E-R-O-M-A.",
      maak=lambda o: d.code(7, woord="OVEROMA", afleiders="KSB", opl=o), held="1f36e", echt_plaats="Groot-Brittannië", nieuws="Een Britse familie at een kerstpudding van 52 jaar oud.", bron="UPI, 14 december 2026")
    z(B, nr=214, dag=6, techniek="Echt of nep?", sterk=1, plaats="Zondag", kop="Echt of verzonnen?", vraag="Welke kop heb ik verzonnen?", soort="week", ballon="Roekoe. Twee ken je al.",
      maak=lambda o: d.koppen3(4, [("1f40e", "Vijf paarden op de ringweg"), ("1f996", "Gestolen dino staat langs de weg")], ("1f9a6", "Otter steelt fiets van postbode"), opl=o),
      dagen=[("ma", "Beersel: vijf paarden los"), ("di", "Blaine: dino langs de weg"), ("wo", "Schinnen: rendier gestolen"), ("do", "East Providence: kerstman weg"), ("vr", "Schaarbeek: sokkels leeg"), ("za", "Groot-Brittannië: oude pudding")])
    return (A, "SNAVEL"), (B, "DUIVEN")
d.varianten = lambda z: []
for L, w in weken():
    for r in asyncio.run(d.render(sys.argv[1], L, w)): print(r)
