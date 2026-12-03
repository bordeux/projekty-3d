"""Modul do polki 2U (polka.py) na mini PC 114 x 106 x 44 mm (GMKtec).

Kaseta z trzema wpustami "jaskolczy ogon" od spodu, wsuwana od przodu w rowki polki.
Wpusty maja dlugosc rowkow polki (40 mm), wiec modul zatrzymuje sie zlicowany z frontem polki.
Mini PC wsuwa sie do kasety od tylu i blokuje dwoma kolkami za tylna scianka;
z przodu trzyma go ramka dookola frontu.

Uruchom:  /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd modul-minipc.py
Wynik: modul-minipc.stl (drukuj frontem na stole, jak w pliku, bez podpor),
       kolek-minipc.stl (2 szt., lbem na stole), modul-minipc.step (w pozycji na polce)
Uklad jak w polka.py: X = szerokosc szafy, Y = glebokosc (0 = front blatu), Z = gora (0 = spod polki).
"""
import math
import os

import FreeCAD as App
import Part
import MeshPart

V = App.Vector

# ---- parametry (mm) -------------------------------------------------------
PC_SZER, PC_GL, PC_WYS = 114.0, 106.0, 44.0   # mini PC: szerokosc frontu, glebokosc, wysokosc
LUZ = 0.8                   # luz gniazda na strone (szerokosc, glebokosc)
LUZ_WYS = 0.6               # luz gniazda na wysokosc (lacznie)
SCIANA = 3.0                # dno, dach, scianki boczne
RAMKA = 3.0                 # grubosc ramki z przodu
RAMKA_DOL, RAMKA_GORA, RAMKA_BOK = 2.0, 2.0, 2.0   # ile ramka zachodzi na front mini PC
KOLEK_D = 5.0               # kolki blokujace z tylu
KOLEK_OD_BOKU = 14.0
HEX = 10.0                  # plaster miodu w dnie i dachu: rozmiar oczka (pod klucz)
HEX_ZEBRO = 2.4
OKNO_WYS = 14.0             # dwa okna w kazdej sciance bocznej (na boczne kratki mini PC)
# wspolne z polka.py - musza byc takie same
PANEL = 482.6
BLAT = 14.0                 # gorna powierzchnia blatu
PODZIALKA = 25.0
JO_SZYJKA, JO_GLOWA, JO_GL = 5.0, 8.0, 4.0
JO_LUZ = 0.2                # luz wpustu na strone
ROWEK_DL = 40.0             # dlugosc rowkow polki
WYS_NAD_BLATEM = 74.1
# polozenie na polce (tylko do podgladu i pliku STEP): srodkowy wpust w rowku nr ROWEK od srodka polki
ROWEK = -4
WPUSTY = (-2, 0, 2)         # wpusty w rowkach ROWEK + n
# ---------------------------------------------------------------------------

OUT = os.path.dirname(os.path.abspath(__file__))
GN_SZER, GN_GL, GN_WYS = PC_SZER + 2 * LUZ, PC_GL + 2 * LUZ, PC_WYS + LUZ_WYS
XC = PANEL / 2.0 + ROWEK * PODZIALKA
X0, X1 = XC - GN_SZER / 2.0, XC + GN_SZER / 2.0       # gniazdo
XA, XB = X0 - SCIANA, X1 + SCIANA                    # obrys modulu
YF = 0.0                                             # front modulu zlicowany z frontem polki
YG = RAMKA                                           # przod gniazda
Y1 = YG + GN_GL                                          # tyl mini PC
KOLEK_Y = Y1 + KOLEK_D / 2.0 + 0.3
D = KOLEK_Y + KOLEK_D / 2.0 + 3.0
ZD = BLAT                                            # spod dna
H = SCIANA + GN_WYS + SCIANA
assert H <= WYS_NAD_BLATEM - 1.0
assert XB - XA <= 5 * PODZIALKA                      # modul miesci sie w 5 podzialkach
KOLKI_X = (X0 + KOLEK_OD_BOKU, X1 - KOLEK_OD_BOKU)


def jaskolka(xc, y0, dl, luz):
    a, g, d = JO_SZYJKA / 2 - luz, JO_GLOWA / 2 - luz, JO_GL - luz
    p = [V(xc - a, y0, ZD), V(xc - g, y0, ZD - d), V(xc + g, y0, ZD - d), V(xc + a, y0, ZD)]
    return Part.Face(Part.makePolygon(p + [p[0]])).extrude(V(0, dl, 0))


b = Part.makeBox(XB - XA, D - YF, H, V(XA, YF, ZD))                                  # kaseta
b = b.cut(Part.makeBox(GN_SZER, D, GN_WYS, V(X0, YG, ZD + SCIANA)))                   # gniazdo, otwarte z tylu
b = b.cut(Part.makeBox(GN_SZER - 2 * RAMKA_BOK, RAMKA + 2, GN_WYS - RAMKA_DOL - RAMKA_GORA,
                       V(X0 + RAMKA_BOK, YF - 1, ZD + SCIANA + RAMKA_DOL)))          # okno na front
# plaster miodu w dnie i dachu (wierzcholkiem w strone Y, zeby drukowal sie bez podpor)
r = HEX / math.sqrt(3)
dx, dy = HEX + HEX_ZEBRO, (HEX + HEX_ZEBRO) * math.sqrt(3) / 2.0
xa, xb, ya, yb = X0 + 5 + HEX / 2, X1 - 5 - HEX / 2, YG + 5 + r, Y1 - 4 - r
rows = int((yb - ya) / dy) + 1
oy = ya + ((yb - ya) - (rows - 1) * dy) / 2.0
hexy = []
for j in range(rows):
    n0 = int((xb - xa) / dx) + 1
    n = n0 - (j % 2)                                   # co drugi rzad przesuniety o pol podzialki
    ox = xa + ((xb - xa) - (n0 - 1) * dx) / 2.0 + (dx / 2.0 if j % 2 else 0.0)
    for i in range(n):
        cx, cy = ox + i * dx, oy + j * dy
        pts = [V(cx + r * math.sin(math.radians(a)), cy + r * math.cos(math.radians(a)), ZD) for a in range(0, 361, 60)]
        hexy.append(Part.Face(Part.makePolygon(pts)).extrude(V(0, 0, H + 1)))
for i, h1 in enumerate(hexy):                          # zebra miedzy oczkami musza byc ciagle
    for h2 in hexy[i + 1:]:
        assert h1.distToShape(h2)[0] > HEX_ZEBRO - 0.01
b = b.cut(Part.makeCompound(hexy))
# okna w sciankach bocznych: dwa pasy, zeby mosty przy druku byly krotkie
zs = ZD + SCIANA + GN_WYS / 2.0
for z0 in (zs - OKNO_WYS - 2.0, zs + 2.0):
    b = b.cut(Part.makeBox(XB - XA + 2, GN_GL - 30, OKNO_WYS, V(XA - 1, YG + 15, z0)))
# otwory na kolki: przez dach i dno, tuz za tylna scianka mini PC
for x in KOLKI_X:
    b = b.cut(Part.makeCylinder(KOLEK_D / 2.0 + 0.15, H + 1, V(x, KOLEK_Y, ZD)))
# wpusty od spodu: koncza sie tam, gdzie rowki polki, i to jest ogranicznik
for n in WPUSTY:
    b = b.fuse(jaskolka(XC + n * PODZIALKA, 0.0, ROWEK_DL - 0.5, JO_LUZ))
b = b.removeSplitter()
assert b.isValid() and len(b.Solids) == 1

kolek = Part.makeCylinder(4.5, 2.0).fuse(Part.makeCylinder(KOLEK_D / 2.0, H + 2.0))

b.exportStep(os.path.join(OUT, "modul-minipc.step"))
druk = b.copy(); druk.rotate(V(0, 0, 0), V(1, 0, 0), 90)                             # front na stol
bbd = druk.BoundBox; druk.translate(V(-bbd.XMin, -bbd.YMin, -bbd.ZMin))
MeshPart.meshFromShape(Shape=druk, LinearDeflection=0.05, AngularDeflection=0.2).write(os.path.join(OUT, "modul-minipc.stl"))
MeshPart.meshFromShape(Shape=kolek, LinearDeflection=0.03, AngularDeflection=0.2).write(os.path.join(OUT, "kolek-minipc.stl"))

PODGLAD = os.environ.get("PODGLAD")
if PODGLAD:
    pc = [Part.makeBox(PC_SZER, PC_GL, PC_WYS, V(X0 + LUZ, YG + LUZ, ZD + SCIANA + 0.3))]
    for x in KOLKI_X:
        k = kolek.copy(); k.rotate(V(0, 0, 0), V(1, 0, 0), 180); k.translate(V(x, KOLEK_Y, ZD + H + 2.0)); pc.append(k)
    MeshPart.meshFromShape(Shape=b, LinearDeflection=0.1, AngularDeflection=0.3).write(os.path.join(PODGLAD, "modul.stl"))
    MeshPart.meshFromShape(Shape=Part.makeCompound(pc), LinearDeflection=0.1, AngularDeflection=0.3).write(os.path.join(PODGLAD, "pc.stl"))
    polka = Part.Shape(); polka.read(os.path.join(OUT, "polka.step"))
    print("KOLIZJA modul/polka %.3f mm3 | modul/pc %.3f mm3" % (b.common(polka).Volume, b.common(pc[0]).Volume))

print("WYNIK modul %.1f x %.1f x %.1f mm | %.1f cm3 | druk %.1f x %.1f x %.1f | gniazdo %.1f x %.1f x %.1f | oczek %d | kolek dl. %.1f | zapas nad modulem %.1f" % (
    b.BoundBox.XLength, b.BoundBox.YLength, b.BoundBox.ZLength, b.Volume / 1000.0, druk.BoundBox.XLength, druk.BoundBox.YLength, druk.BoundBox.ZLength,
    GN_SZER, GN_GL, GN_WYS, len(hexy), H + 2.0, WYS_NAD_BLATEM - H))
