"""Modul na UniFi Flex Mini 2.5G (117,1 x 90 x 21,2 mm), dopinany z prawej strony uchwytu
z uchwyt.py przez zlacze "jaskolczy ogon". Wsuwa sie od przodu.

Switch wsuwa sie od tylu do kasety i blokuje dwoma kolkami (te same co w uchwycie: kolek.stl).
Prawa sciana ma takie same rowki jak uchwyt, wiec mozna dopiac kolejny modul.

Uruchom:  /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd modul-flex-mini.py
Wynik: modul-flex-mini.stl (drukuj frontem na stole, jak w pliku, bez podpor), modul-flex-mini.step
Uklad jak w uchwyt.py: X = szerokosc (0 = lewa krawedz panelu), Y = glebokosc (0 = front), Z = gora.
"""
import math
import os

import FreeCAD as App
import Part
import MeshPart

V = App.Vector

# ---- parametry wspolne z uchwyt.py (musza byc takie same) --------------------
X_UCHWYTU = 208.9           # prawa krawedz uchwytu (szerokosc uchwytu z wyniku uchwyt.py)
WYS = 44.45 - 0.85
H_ZLACZA, Z0 = 34.6, 4.5    # wysokosc i dol sciany ze zlaczem (kaseta uchwytu)
JO_SZYJKA, JO_GLOWA, JO_GL = 5.0, 8.0, 4.0
JO_OD_KRAWEDZI = 4.5
JO_LUZ = 0.2
SCIANA_P = 8.0              # prawa sciana z rowkami na kolejny modul
KOLNIERZ, BLACHA_SZYNY = 6.0, 2.0
ZACZEP_GR = KOLNIERZ + BLACHA_SZYNY
ZACZEP_WYS, ZACZEP_SZER = 4.0, 10.0
STOPKA, NOZKA_GR = 0.8, 6.0
KOLEK_D = 5.0
HEX, HEX_ZEBRO = 10.0, 2.4
# ---- parametry modulu ---------------------------------------------------------
SW_SZER, SW_GL, SW_WYS = 117.1, 90.0, 21.2   # Flex Mini 2.5G, z modelu STEP producenta
LUZ = 0.6                   # luz gniazda na strone (szerokosc)
LUZ_GL = 0.8                # luz na glebokosc (lacznie)
LUZ_WYS = 0.6               # luz na wysokosc (lacznie)
ODSTEP = 0.3                # szczelina miedzy uchwytem a modulem
SCIANA_L = 4.0              # lewa sciana (niesie wpusty)
SCIANA = 3.0                # dno, dach
RAMKA = 3.0                 # grubosc ramki z przodu
# okno na porty wzgledem srodka switcha (x) i srodka wysokosci (z); z modelu: RJ45 x -45,6..35, z -5..8,6;
# USB-C do x 47,5; dioda przy x -51
OKNO_X0, OKNO_X1 = -53.5, 50.0
OKNO_Z0, OKNO_Z1 = -8.1, 9.6
KOLEK_OD_SRODKA = 25.0      # kolki przy plaskiej czesci tylu (rogi switcha sa zaokraglone)
# ---------------------------------------------------------------------------

OUT = os.path.dirname(os.path.abspath(__file__))
GN_SZER, GN_GL, GN_WYS = SW_SZER + 2 * LUZ, SW_GL + LUZ_GL, SW_WYS + LUZ_WYS
XA = X_UCHWYTU + ODSTEP
X0 = XA + SCIANA_L
X1 = X0 + GN_SZER
L = X1 + SCIANA_P
XC = (X0 + X1) / 2.0
ZC = WYS / 2.0
HK = GN_WYS + 2 * SCIANA              # wysokosc kasety
ZK = ZC - HK / 2.0                    # dol kasety
Y1 = RAMKA + GN_GL
KOLEK_Y = Y1 + KOLEK_D / 2.0 + 0.3
D = KOLEK_Y + KOLEK_D / 2.0 + 3.0
JO_Z = (Z0 + JO_OD_KRAWEDZI, Z0 + H_ZLACZA - JO_OD_KRAWEDZI)


def jaskolka(xf, kier, zc, y0, dl, luz=0.0):
    """Profil jaskolczego ogona od powierzchni x=xf w kierunku kier (+1/-1 w X)."""
    a, g, d = JO_SZYJKA / 2 - luz, JO_GLOWA / 2 - luz, JO_GL - luz
    p = [V(xf - kier * 0.01, y0, zc - a), V(xf + kier * d, y0, zc - g), V(xf + kier * d, y0, zc + g), V(xf - kier * 0.01, y0, zc + a)]
    return Part.Face(Part.makePolygon(p + [p[0]])).extrude(V(0, dl, 0))


b = Part.makeBox(L - XA, D, HK, V(XA, 0, ZK))                              # kaseta
b = b.fuse(Part.makeBox(SCIANA_L, D, H_ZLACZA, V(XA, 0, Z0)))              # lewa sciana
b = b.fuse(Part.makeBox(SCIANA_P, D, H_ZLACZA, V(X1, 0, Z0)))              # prawa sciana
b = b.cut(Part.makeBox(GN_SZER, D, GN_WYS, V(X0, RAMKA, ZK + SCIANA)))     # gniazdo, otwarte z tylu
b = b.cut(Part.makeBox(OKNO_X1 - OKNO_X0, RAMKA + 2, OKNO_Z1 - OKNO_Z0, V(XC + OKNO_X0, -1, ZC + OKNO_Z0)))
# plaster miodu w dnie i dachu
r = HEX / math.sqrt(3)
dx, dy = HEX + HEX_ZEBRO, (HEX + HEX_ZEBRO) * math.sqrt(3) / 2.0
xa, xb, ya, yb = X0 + 5 + HEX / 2, X1 - 5 - HEX / 2, RAMKA + 5 + r, Y1 - 4 - r
rows = int((yb - ya) / dy) + 1
oy = ya + ((yb - ya) - (rows - 1) * dy) / 2.0
hexy = []
for j in range(rows):
    n0 = int((xb - xa) / dx) + 1
    n = n0 - (j % 2)
    ox = xa + ((xb - xa) - (n0 - 1) * dx) / 2.0 + (dx / 2.0 if j % 2 else 0.0)
    for i in range(n):
        cx, cy = ox + i * dx, oy + j * dy
        pts = [V(cx + r * math.sin(math.radians(a)), cy + r * math.cos(math.radians(a)), ZK - 1) for a in range(0, 361, 60)]
        hexy.append(Part.Face(Part.makePolygon(pts)).extrude(V(0, 0, HK + 2)))
for i, h1 in enumerate(hexy):
    for h2 in hexy[i + 1:]:
        assert h1.distToShape(h2)[0] > HEX_ZEBRO - 0.01
b = b.cut(Part.makeCompound(hexy))
# okna w bocznych scianach (miedzy wpustami)
b = b.cut(Part.makeBox(L - XA + 2, GN_GL - 24, 12.0, V(XA - 1, RAMKA + 12, ZC - 6.0)))
# wpusty (meska strona) na lewej scianie - pasuja do rowkow uchwytu
for zc in JO_Z:
    b = b.fuse(jaskolka(XA, -1, zc, 0, D, JO_LUZ))
    b = b.fuse(Part.makeBox(ODSTEP + 0.1, D, JO_SZYJKA - 2 * JO_LUZ, V(X_UCHWYTU - 0.1, 0, zc - JO_SZYJKA / 2 + JO_LUZ)))
# rowki w prawej scianie na kolejny modul, przelotowe
for zc in JO_Z:
    b = b.cut(jaskolka(L, -1, zc, -1.0, D + 2.0))
# zaczepy na fronty urzadzen nad i pod, na obu koncach; nozka pod prawym koncem
for x in (XA, L - ZACZEP_SZER):
    b = b.fuse(Part.makeBox(ZACZEP_SZER, ZACZEP_GR, Z0 + ZACZEP_WYS, V(x, 0, -ZACZEP_WYS)))
    b = b.fuse(Part.makeBox(ZACZEP_SZER, ZACZEP_GR, Z0 + ZACZEP_WYS, V(x, 0, Z0 + H_ZLACZA)))
b = b.fuse(Part.makeBox(NOZKA_GR, D, Z0 + STOPKA, V(L - NOZKA_GR, 0, -STOPKA)))
# otwory na kolki
KOLKI_X = (XC - KOLEK_OD_SRODKA, XC + KOLEK_OD_SRODKA)
for x in KOLKI_X:
    b = b.cut(Part.makeCylinder(KOLEK_D / 2.0 + 0.15, HK + 2, V(x, KOLEK_Y, ZK - 1)))
b = b.removeSplitter()
assert b.isValid() and len(b.Solids) == 1

b.exportStep(os.path.join(OUT, "modul-flex-mini.step"))
druk = b.copy(); druk.rotate(V(0, 0, 0), V(1, 0, 0), 90)
bd = druk.BoundBox; druk.translate(V(-bd.XMin, -bd.YMin, -bd.ZMin))
MeshPart.meshFromShape(Shape=druk, LinearDeflection=0.05, AngularDeflection=0.2).write(os.path.join(OUT, "modul-flex-mini.stl"))

PODGLAD = os.environ.get("PODGLAD")
if PODGLAD:
    uch = Part.Shape(); uch.read(os.path.join(OUT, "uchwyt-switch.step"))
    kolizja = b.common(uch).Volume
    print("WYNIK kolizja z uchwytem: %.3f mm3" % kolizja)
    mock = []
    step = os.environ.get("FLEX_STEP")
    if step:
        sw = Part.Shape(); sw.read(step); sw.translate(V(XC, RAMKA + 0.4, ZC)); mock.append(sw)
        print("WYNIK kolizja ze switchem: %.3f mm3" % sum(b.common(s).Volume for s in sw.Solids if s.Volume > 1000))
    MeshPart.meshFromShape(Shape=Part.makeCompound([b, uch]), LinearDeflection=0.1, AngularDeflection=0.3).write(os.path.join(PODGLAD, "asm.stl"))
    if mock:
        MeshPart.meshFromShape(Shape=Part.makeCompound(mock), LinearDeflection=0.1, AngularDeflection=0.3).write(os.path.join(PODGLAD, "mock.stl"))
bb = b.BoundBox
print("WYNIK modul %.1f x %.1f x %.1f mm | %.1f cm3 | druk %.1f x %.1f x %.1f | gniazdo %.1f x %.1f x %.1f | oczek %d | prawa krawedz x=%.1f (%.1f od lewej szyny)" % (
    bb.XLength, bb.YLength, bb.ZLength, b.Volume / 1000.0, druk.BoundBox.XLength, druk.BoundBox.YLength, druk.BoundBox.ZLength,
    GN_SZER, GN_GL, GN_WYS, len(hexy), L, L - 16.3))
