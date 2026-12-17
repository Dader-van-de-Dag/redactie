import asyncio, sys
import duif2 as d
ZW = dict(kr=(7, 9), ys=[d.SH - 178, 495, 395, 295, 196], hoek=18)
L = []
def z(**k): L.append(dict(k, dag=4, sterk=3))
z(nr="A", techniek="Zoek 'm", plaats="Dennendrum", kop="Boom 27 km verderop", vraag="Waar staat de kerstboom?", ballon="Roekoe. Ik zie 'm al.", ballon2="Roekoe. Tussen de dennen!", vraag2="Daar staat hij.",
  maak=lambda o: d.zoek(41, doel="1f384", lijkt=("1f407", "1f43f", "1f415", "1f98c", "1f410", "1f402"), zicht=(.15, .30), opl=o), held="1f384",
  echt_plaats="Dundrum (Noord-Ierland)", nieuws="De gestolen kerstboom van Dundrum is teruggevonden in Lisburn.", bron="4NI, 15 december 2026")
z(nr="B", techniek="Eén is anders", plaats="Eendattle", kop="12.209 badeendjes", vraag="Welk eendje zwemt verkeerd?", ballon="Roekoe. Eentje spoort niet.", ballon2="Roekoe. Tegen de stroom in.", vraag2="Deze kijkt de andere kant op.",
  maak=lambda o: d.anders(17, kol=9, rij=10, opl=o), held="svg:" + d.EEND, echt_plaats="Seattle (VS)", nieuws="Een vrouw uit Seattle heeft 12.209 badeendjes verzameld.", bron="UPI, 16 december 2026")
z(nr="C", techniek="Volg de draad", plaats="Lichtaska", kop="Eland vol lampjes", vraag="Welk snoer zit aan de eland?", ballon="Roekoe. Volg het snoer.", ballon2="Roekoe. Wat een knoop!",
  maak=lambda o: d.draad(23, opl=o, spook="1face", andere=("1f381", "26c4"), **ZW), held="1face", echt_plaats="Alaska (VS)", nieuws="Twee vechtende elanden raakten verstrikt in kerstverlichting.", bron="UPI, 16 december 2026")
z(nr="D", techniek="Wie was het?", plaats="Beeldbeek", kop="Sokkels leeg", vraag="Wie nam het beeld mee?", ballon="Roekoe. Streep weg wie niet past.",
  maak=lambda o: d.wie(19, opl=o, dader_kop="1f99d", zwaar=True), held="1f5ff", echt_plaats="Schaarbeek (België)", nieuws="In Schaarbeek zijn standbeelden gestolen. De gemeente vraagt giften voor nieuwe.", bron="VRT NWS, 16 december 2026")
z(nr="E", techniek="Ooggetuige", plaats="Santavidence", kop="Reuzenkerstman weg", soort="getuige", seed=14, held="1f385",
  echt_plaats="East Providence (VS)", nieuws="Bij een restaurant is een opblaaskerstman van bijna vier meter gestolen.", bron="NBC 10, 14 december 2026")
d.varianten = lambda z: []
for r in asyncio.run(d.render(sys.argv[1], L, "SNAVEL")): print(r)
