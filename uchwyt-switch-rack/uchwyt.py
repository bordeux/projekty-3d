"""Uchwyt rack 19" 1U na maly switch (keepLINK 8x2.5G + SFP+, 175 x 73 x 28 mm), mocowany
do lewej szyny; wolny koniec stoi nozka na urzadzeniu ponizej. Kaseta jest wysrodkowana
w pionie, wiec nad i pod nia zostaje szczelina na powietrze.

Switch wsuwa sie od tylu do zamknietej kasety i blokuje dwoma kolkami za tylna scianka.
Z przodu trzyma go ramka dookola portow, wiec nie wysunie sie w zadna strone.

Uruchom:  /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd uchwyt.py
Wynik: uchwyt-switch.stl (drukuj frontem na stole, jak w pliku, bez podpor),
       kolek.stl (2 szt., lbem na stole), uchwyt-switch.step (w pozycji montazowej)
Uklad: X = szerokosc szafy (0 = lewa krawedz panelu), Y = glebokosc (0 = front), Z = gora.
STRONA = "prawa" daje lustrzane odbicie na prawa szyne.
"""
import math
import os

import FreeCAD as App
import Part
import MeshPart

V = App.Vector

# ---- parametry (mm) -------------------------------------------------------
STRONA = "lewa"
SW_SZER, SW_GL, SW_WYS = 175.0, 73.0, 28.0   # switch: szerokosc, glebokosc, wysokosc
LUZ = 0.8                   # luz gniazda na strone (szerokosc, glebokosc)
LUZ_WYS = 0.6               # luz gniazda na wysokosc (lacznie)
U = 44.45
WYS = U - 0.85              # wysokosc kolnierza (1U)
USZKO = (482.6 - 450.0) / 2.0 + 2.0   # kolnierz: od krawedzi panelu do 2 mm za szyna
OTWOR_X = (482.6 - 465.1) / 2.0       # os otworow szyny od krawedzi panelu
POLICZEK = 6.0              # sciana przy szynie (pelna wysokosc 1U)
SCIANA = 3.0                # dno, dach, sciana boczna
RAMKA = 3.0                 # grubosc ramki z przodu (i kolnierza razem z nia = 6)
RAMKA_DOL, RAMKA_GORA, RAMKA_BOK = 3.0, 2.0, 2.0   # ile ramka zachodzi na front switcha
KOLEK_D = 5.0               # kolki blokujace z tylu (zamiast nich pasuja sruby M5 x 40)
KOLEK_OD_BOKU = 14.0
STOPKA = 0.8                # o ile nozka wystaje ponizej 1U (szczelina do urzadzenia ponizej)
NOZKA_GR = 6.0              # grubosc nozki pod wolnym koncem
# zlacze na przyszly modul: dwa rowki "jaskolczy ogon" w prawej scianie, przelotowe
SCIANA_P = 8.0              # grubosc prawej sciany (miesci rowki)
JO_SZYJKA, JO_GLOWA, JO_GL = 5.0, 8.0, 4.0   # rowek: szerokosc przy powierzchni, w glebi, glebokosc
JO_OD_KRAWEDZI = 4.5        # os rowka od dna / dachu kasety
JO_LUZ = 0.2                # luz wpustu na strone
# zaczepy z przodu wolnego konca: zachodza na fronty urzadzen nad i pod, zeby konca nie dalo sie wcisnac w glab
ZACZEP_WYS = 4.0            # o ile zaczep wychodzi poza 1U w gore i w dol
ZACZEP_SZER = 10.0
KOLNIERZ = 6.0              # grubosc kolnierza (na przedniej stronie szyny)
BLACHA_SZYNY = 2.0          # grubosc blachy szyny: sasiedzi sa przykreceni od tylu, ich front jest w plaszczyznie tylu szyny
ZACZEP_GR = KOLNIERZ + BLACHA_SZYNY    # zaczep siega od frontu uchwytu do frontu sasiadow
HEX = 10.0                  # plaster miodu: rozmiar oczka (pod klucz)
HEX_ZEBRO = 2.4             # grubosc zeber miedzy oczkami
# ---------------------------------------------------------------------------

OUT = os.path.dirname(os.path.abspath(__file__))
GN_SZER, GN_GL, GN_WYS = SW_SZER + 2 * LUZ, SW_GL + 2 * LUZ, SW_WYS + LUZ_WYS
X0 = USZKO + POLICZEK
X1 = X0 + GN_SZER
L = X1 + SCIANA_P
Y0 = RAMKA
Y1 = Y0 + GN_GL                       # tyl switcha
KOLEK_Y = Y1 + KOLEK_D / 2.0 + 0.3
D = KOLEK_Y + KOLEK_D / 2.0 + 3.0
H = SCIANA + GN_WYS + SCIANA          # wysokosc kasety
Z0 = (WYS - H) / 2.0                  # kaseta wysrodkowana w pionie
KOLKI_X = (X0 + KOLEK_OD_BOKU, X1 - KOLEK_OD_BOKU)

b = Part.makeBox(L - USZKO, D, H, V(USZKO, 0, Z0))                          # kaseta
b = b.fuse(Part.makeBox(POLICZEK, D, WYS, V(USZKO, 0, 0)))                 # policzek
b = b.fuse(Part.makeBox(USZKO, KOLNIERZ, WYS))                             # kolnierz
b = b.cut(Part.makeBox(GN_SZER, D, GN_WYS, V(X0, Y0, Z0 + SCIANA)))             # gniazdo, otwarte z tylu
b = b.cut(Part.makeBox(GN_SZER - 2 * RAMKA_BOK, RAMKA + 2, GN_WYS - RAMKA_DOL - RAMKA_GORA,
                       V(X0 + RAMKA_BOK, -1, Z0 + SCIANA + RAMKA_DOL)))         # okno na porty
# plaster miodu w dnie i dachu (wierzcholkiem w strone Y, zeby drukowal sie bez podpor)
r = HEX / math.sqrt(3)
dx, dy = HEX + HEX_ZEBRO, (HEX + HEX_ZEBRO) * math.sqrt(3) / 2.0
xa, xb, ya, yb = X0 + 5 + HEX / 2, X1 - 5 - HEX / 2, Y0 + 5 + r, Y1 - 4 - r
rows = int((yb - ya) / dy) + 1
oy = ya + ((yb - ya) - (rows - 1) * dy) / 2.0
hexy = []
for j in range(rows):
    n0 = int((xb - xa) / dx) + 1
    n = n0 - (j % 2)                                   # co drugi rzad przesuniety o pol podzialki
    ox = xa + ((xb - xa) - (n0 - 1) * dx) / 2.0 + (dx / 2.0 if j % 2 else 0.0)
    for i in range(n):
        cx, cy = ox + i * dx, oy + j * dy
        pts = [V(cx + r * math.sin(math.radians(a)), cy + r * math.cos(math.radians(a)), -1) for a in range(0, 361, 60)]
        hexy.append(Part.Face(Part.makePolygon(pts)).extrude(V(0, 0, WYS + 2)))
for i, h1 in enumerate(hexy):                          # zebra miedzy oczkami musza byc ciagle
    for h2 in hexy[i + 1:]:
        assert h1.distToShape(h2)[0] > HEX_ZEBRO - 0.01
b = b.cut(Part.makeCompound(hexy))
# okna na boczne szczeliny switcha
b = b.cut(Part.makeBox(L + 2, GN_GL - 24, 16, V(USZKO - 1, Y0 + 12, Z0 + SCIANA + 6)))
# nozka pod wolnym koncem: od dna kasety do urzadzenia ponizej
b = b.fuse(Part.makeBox(NOZKA_GR, D, Z0 + STOPKA, V(L - NOZKA_GR, 0, -STOPKA)))
# rowki zlacza: przelotowe, modul mozna wsunac od przodu albo od tylu (opor musi miec modul)
def jaskolka(zc, y0, dl, luz=0.0):
    a, g, d = JO_SZYJKA / 2 - luz, JO_GLOWA / 2 - luz, JO_GL - luz
    p = [V(L + 0.01, y0, zc - a), V(L - d, y0, zc - g), V(L - d, y0, zc + g), V(L + 0.01, y0, zc + a)]
    return Part.Face(Part.makePolygon(p + [p[0]])).extrude(V(0, dl, 0))
JO_Z = (Z0 + JO_OD_KRAWEDZI, Z0 + H - JO_OD_KRAWEDZI)
for zc in JO_Z:
    b = b.cut(jaskolka(zc, -1.0, D + 2.0))
# zaczepy leza w plaszczyznie frontu, czyli na stole drukarki - bez nawisow
# osobno nad dachem i pod dnem kasety, zeby nie zaslanialy rowkow zlacza w prawej scianie
b = b.fuse(Part.makeBox(ZACZEP_SZER, ZACZEP_GR, Z0 + ZACZEP_WYS, V(L - ZACZEP_SZER, 0, -ZACZEP_WYS)))
b = b.fuse(Part.makeBox(ZACZEP_SZER, ZACZEP_GR, Z0 + ZACZEP_WYS, V(L - ZACZEP_SZER, 0, Z0 + H)))
# otwory na kolki: przez dach i dno, tuz za tylna scianka switcha
for x in KOLKI_X:
    b = b.cut(Part.makeCylinder(KOLEK_D / 2.0 + 0.15, H + 2, V(x, KOLEK_Y, Z0 - 1)))
# otwory fasolkowe na sruby rack
for z in (6.35 - 0.425, 38.1 - 0.425):
    for ddx in (-1.75, 1.75):
        b = b.cut(Part.makeCylinder(3.4, KOLNIERZ + 2, V(OTWOR_X + ddx, -1, z), V(0, 1, 0)))
    b = b.cut(Part.makeBox(3.5, KOLNIERZ + 2, 6.8, V(OTWOR_X - 1.75, -1, z - 3.4)))
b = b.removeSplitter()
if STRONA == "prawa":
    b = b.mirror(V(0, 0, 0), V(1, 0, 0))
assert b.isValid() and len(b.Solids) == 1

# probka wpustu (meska strona zlacza) do sprawdzenia pasowania i jako wzor dla przyszlego modulu
test = Part.makeBox(4.0, 30.0, JO_Z[1] - JO_Z[0] + 12.0, V(L + 0.3, RAMKA, JO_Z[0] - 6.0))
for zc in JO_Z:
    test = test.fuse(jaskolka(zc, RAMKA, 30.0, JO_LUZ).fuse(Part.makeBox(0.4, 30.0, JO_SZYJKA - 2 * JO_LUZ, V(L, RAMKA, zc - JO_SZYJKA / 2 + JO_LUZ))))
test = test.removeSplitter(); assert test.isValid() and len(test.Solids) == 1
tp = test.copy(); tp.rotate(V(0, 0, 0), V(1, 0, 0), 90); tb = tp.BoundBox; tp.translate(V(-tb.XMin, -tb.YMin, -tb.ZMin))
MeshPart.meshFromShape(Shape=tp, LinearDeflection=0.03, AngularDeflection=0.2).write(os.path.join(OUT, "zlacze-test.stl"))
kolek = Part.makeCylinder(4.5, 2.0).fuse(Part.makeCylinder(KOLEK_D / 2.0, H + 2.0))

b.exportStep(os.path.join(OUT, "uchwyt-switch.step"))
druk = b.copy(); druk.rotate(V(0, 0, 0), V(1, 0, 0), 90); druk.translate(V(0, 0, 0))   # front na stol
bbd = druk.BoundBox; druk.translate(V(-bbd.XMin, -bbd.YMin, -bbd.ZMin))
MeshPart.meshFromShape(Shape=druk, LinearDeflection=0.05, AngularDeflection=0.2).write(os.path.join(OUT, "uchwyt-switch.stl"))
MeshPart.meshFromShape(Shape=kolek, LinearDeflection=0.03, AngularDeflection=0.2).write(os.path.join(OUT, "kolek.stl"))
PODGLAD = os.environ.get("PODGLAD")
if PODGLAD:
    sw = [Part.makeBox(SW_SZER, SW_GL, SW_WYS, V(X0 + LUZ, Y0 + LUZ, Z0 + SCIANA + 0.3))]
    sw.append(test)
    for x in KOLKI_X:
        k = kolek.copy(); k.rotate(V(0, 0, 0), V(1, 0, 0), 180); k.translate(V(x, KOLEK_Y, Z0 + H + 2.0)); sw.append(k)
    MeshPart.meshFromShape(Shape=b, LinearDeflection=0.1, AngularDeflection=0.3).write(os.path.join(PODGLAD, "asm.stl"))
    MeshPart.meshFromShape(Shape=Part.makeCompound(sw), LinearDeflection=0.1, AngularDeflection=0.3).write(os.path.join(PODGLAD, "mock.stl"))
bb = b.BoundBox
print("WYNIK uchwyt %.1f x %.1f x %.1f mm | %.1f cm3 | druk %.1f x %.1f x %.1f | gniazdo %.1f x %.1f x %.1f | oczek %d | kolek dl. %.1f | szczelina gora/dol %.1f" % (
    bb.XLength, bb.YLength, bb.ZLength, b.Volume / 1000.0, druk.BoundBox.XLength, druk.BoundBox.YLength, druk.BoundBox.ZLength,
    GN_SZER, GN_GL, GN_WYS, len(hexy), H + 2.0, Z0))
