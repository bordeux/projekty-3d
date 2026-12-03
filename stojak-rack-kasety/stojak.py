"""Stojak rack 19" 2U na telefony wsuwane od przodu jak kasety/dyski, z korytem na hub USB z tylu.

Uruchom:  /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd stojak.py
Wynik (w tym samym katalogu):
  modul.stl        - segment z kieszeniami, drukuj 3 szt. (podstawa na stole)
  ucho-prawe.stl   - ucho rack, okragle gniazda na nakretki (plasko, wewnetrzna strona na stole)
  ucho-lewe.stl    - ucho rack, szesciokatne gniazda (nakretka sie nie obraca)
  kolek.stl        - kolek ustalajacy przod segmentow, drukuj 4 szt.
  zlozenie.step    - calosc zlozona

Skladanie: ucho-lewe + 3 moduly + ucho-prawe na 2 pretach M6 (oba z tylu, za telefonami),
z przodu miedzy czesciami kolki.
Uklad: X = szerokosc szafy, Y = glebokosc (0 = front), Z = gora.
Telefon stoi na dluzszym boku, wsuwany krotszym bokiem (z gniazdem USB) do tylu.
"""
import math
import os

import FreeCAD as App
import Part
import MeshPart

V = App.Vector

# ---- parametry (mm) -------------------------------------------------------
# szafa 19"
RACK_OTWOR = 450.0
RACK_PANEL = 482.6
RACK_ROZSTAW = 465.1
U = 44.45
WYS_U = 2

# segmenty
LICZBA_MODULOW = 3
LUZ_BOCZNY = 2.0
POLICZEK = 10.0
W = (RACK_OTWOR - 2 * LUZ_BOCZNY - 2 * POLICZEK) / LICZBA_MODULOW

# kieszenie
KIESZENIE = 4               # kieszeni na modul (3 moduly = 12 telefonow)
SZCZELINA = 14.0            # szerokosc kieszeni (telefon w etui do ~13 mm)
SCIANKA = 3.0               # grubosc scianek kieszeni
WYS_SCIANKI = 40.0          # wysokosc scianek nad podstawa
DL_KIESZENI = 155.0         # dlugosc prowadzenia; telefon 160+ mm wystaje z przodu do chwytu
PODSTAWA = 4.0
PODZIALKA = W / KIESZENIE
PRZERWA = PODZIALKA - SZCZELINA - 2 * SCIANKA   # wolna przestrzen miedzy kieszeniami (palce, powietrze)

# listwy z pretami (obie z tylu)
OTWOR_PRETA = 6.6
LISTWA = 16.0
LISTWA_WYS = 18.0           # przednia listwa jest tez ogranicznikiem telefonu
PRET_Z = 9.0

# hub (Savio AK-88: 120 x 53 x 19), lezy plasko portami do gory
HUB_DL, HUB_SZER, HUB_WYS = 120.0, 53.0, 19.0
HUB_LUZ = 1.5

# ucho
KOLNIERZ = 6.0
GNIAZDO_NAKRETKI = 6.0

# kolki ustalajace z przodu
KOLEK_D = 5.0
KOLEK_GL = 6.0              # glebokosc otworu w kazdej czesci
BLOK = 22.0                 # blok z otworem na kolek (glebokosc i wysokosc)
# ---------------------------------------------------------------------------

OUT = os.path.dirname(os.path.abspath(__file__))

Y_LISTWA_A = DL_KIESZENI
Y_KORYTO = Y_LISTWA_A + LISTWA
KORYTO = HUB_SZER + HUB_LUZ
Y_LISTWA_B = Y_KORYTO + KORYTO
D = Y_LISTWA_B + LISTWA
PRETY_Y = (Y_LISTWA_A + LISTWA / 2.0, Y_LISTWA_B + LISTWA / 2.0)
WYS_UCHA = WYS_U * U - 0.85
KOLEK_Y, KOLEK_Z = BLOK / 2.0, BLOK / 2.0 + 1.0
assert D <= 250, "modul nie zmiesci sie na stole 256 mm (D=%.1f)" % D
assert PRZERWA >= 10, "za ciasno miedzy kieszeniami"


def rod_holes(x0, length):
    return [Part.makeCylinder(OTWOR_PRETA / 2.0, length, V(x0, y, PRET_Z), V(1, 0, 0)) for y in PRETY_Y]


def pin_hole(x0, direction):
    return Part.makeCylinder(KOLEK_D / 2.0 + 0.15, KOLEK_GL + 0.5, V(x0, KOLEK_Y, KOLEK_Z), V(direction, 0, 0))


def slot_x(i):
    return PRZERWA / 2.0 + SCIANKA + i * PODZIALKA


def build_module():
    m = Part.makeBox(W, D, PODSTAWA)
    m = m.fuse(Part.makeBox(W, LISTWA, LISTWA_WYS, V(0, Y_LISTWA_A, 0)))
    m = m.fuse(Part.makeBox(W, LISTWA, LISTWA_WYS, V(0, Y_LISTWA_B, 0)))
    for i in range(KIESZENIE):
        xs = slot_x(i)
        for x in (xs - SCIANKA, xs + SZCZELINA):
            m = m.fuse(Part.makeBox(SCIANKA, DL_KIESZENI, WYS_SCIANKI, V(x, 0, PODSTAWA)))
        # lejek ulatwiajacy trafienie telefonem w kieszen
        for pts in ([(xs - 2, -0.01), (xs + 0.01, -0.01), (xs + 0.01, 7)],
                    [(xs + SZCZELINA - 0.01, -0.01), (xs + SZCZELINA + 2, -0.01), (xs + SZCZELINA - 0.01, 7)]):
            p = [V(x, y, PODSTAWA) for x, y in pts]
            m = m.cut(Part.Face(Part.makePolygon(p + [p[0]])).extrude(V(0, 0, WYS_SCIANKI + 1)))
    # bloki na kolki przy obu bokach modulu (w polowkach przerw)
    for x in (0.0, W - PRZERWA / 2.0):
        m = m.fuse(Part.makeBox(PRZERWA / 2.0, BLOK, BLOK))
        m = m.fuse(Part.makeBox(PRZERWA / 2.0, BLOK, BLOK, V(x, 0, 0)))
    m = m.cut(pin_hole(-0.5, 1)).cut(pin_hole(W + 0.5, -1))
    # niskie progi ustalajace hub wzdluz koryta
    for s in (-1, 1):
        x = W / 2 + s * (HUB_DL / 2 + 0.6) - (2.0 if s < 0 else 0.0)
        m = m.fuse(Part.makeBox(2.0, KORYTO, 2.5, V(x, Y_KORYTO, PODSTAWA)))
    for h in rod_holes(-1, W + 2):
        m = m.cut(h)
    m = m.removeSplitter()
    assert m.isValid() and len(m.Solids) == 1
    return m


def build_ear(hex_pocket):
    """Prawe ucho lokalnie: x=0 to strona wewnetrzna (styk z modulem), +x na zewnatrz."""
    prof = [V(0, 0, 0), V(0, D, 0), V(0, D, 34), V(0, 60, WYS_UCHA), V(0, 0, WYS_UCHA), V(0, 0, 0)]
    e = Part.Face(Part.makePolygon(prof)).extrude(V(POLICZEK, 0, 0))
    half = LICZBA_MODULOW * W / 2.0
    e = e.fuse(Part.makeBox(RACK_PANEL / 2.0 - half, KOLNIERZ, WYS_UCHA))
    xh = RACK_ROZSTAW / 2.0 - half
    zs = set()
    for u in range(WYS_U):
        zs.update([u * U + 6.35 - 0.425, u * U + 38.1 - 0.425])
    for z in sorted(zs):
        for dx in (-1.75, 1.75):
            e = e.cut(Part.makeCylinder(3.4, KOLNIERZ + 2, V(xh + dx, -1, z), V(0, 1, 0)))
        e = e.cut(Part.makeBox(3.5, KOLNIERZ + 2, 6.8, V(xh - 1.75, -1, z - 3.4)))
    for h in rod_holes(-1, POLICZEK + 2):
        e = e.cut(h)
    e = e.cut(pin_hole(-0.5, 1))
    x0 = POLICZEK - GNIAZDO_NAKRETKI
    for y in PRETY_Y:
        if hex_pocket:
            r = 10.3 / math.sqrt(3)
            pts = [V(x0, y + r * math.cos(math.radians(a)), PRET_Z + r * math.sin(math.radians(a)))
                   for a in range(0, 361, 60)]
            e = e.cut(Part.Face(Part.makePolygon(pts)).extrude(V(GNIAZDO_NAKRETKI + 1, 0, 0)))
        else:
            e = e.cut(Part.makeCylinder(7.6, GNIAZDO_NAKRETKI + 1, V(x0, y, PRET_Z), V(1, 0, 0)))
    e = e.removeSplitter()
    assert e.isValid() and len(e.Solids) == 1
    return e


def write_stl(shape, name):
    MeshPart.meshFromShape(Shape=shape, LinearDeflection=0.05, AngularDeflection=0.2).write(os.path.join(OUT, name))
    bb = shape.BoundBox
    print("WYNIK %-16s %6.1f x %6.1f x %6.1f mm | %6.1f cm3" % (name, bb.XLength, bb.YLength, bb.ZLength, shape.Volume / 1000.0))


modul = build_module()
ucho_p = build_ear(False)
ucho_l = build_ear(True).mirror(V(0, 0, 0), V(1, 0, 0))
kolek = Part.makeCylinder(KOLEK_D / 2.0 - 0.1, 2 * KOLEK_GL - 0.6)

write_stl(modul, "modul.stl")
p = ucho_p.copy(); p.rotate(V(0, 0, 0), V(0, 1, 0), -90)
l = ucho_l.copy(); l.rotate(V(0, 0, 0), V(0, 1, 0), 90)
write_stl(p, "ucho-prawe.stl")
write_stl(l, "ucho-lewe.stl")
write_stl(kolek, "kolek.stl")

half = LICZBA_MODULOW * W / 2.0
parts = []
for i in range(LICZBA_MODULOW):
    c = modul.copy(); c.translate(V(-half + i * W, 0, 0)); parts.append(c)
c = ucho_p.copy(); c.translate(V(half, 0, 0)); parts.append(c)
c = ucho_l.copy(); c.translate(V(-half, 0, 0)); parts.append(c)
asm = Part.makeCompound(parts)
asm.exportStep(os.path.join(OUT, "zlozenie.step"))

PODGLAD = os.environ.get("STOJAK_PODGLAD")
if PODGLAD:
    ph = []
    for k in (0, 1, 2, 5, 6, 9):     # 6 atrap telefonow 162 x 9 x 78 mm
        x = -half + (k // KIESZENIE) * W + slot_x(k % KIESZENIE) + 2.5
        ph.append(Part.makeBox(9, 162, 78, V(x, DL_KIESZENI - 162, PODSTAWA)))
    ph.append(Part.makeBox(HUB_DL, HUB_SZER, HUB_WYS, V(-HUB_DL / 2, Y_KORYTO + HUB_LUZ / 2, PODSTAWA)))
    for nm, sh in (("asm.stl", asm), ("mock.stl", Part.makeCompound(ph))):
        MeshPart.meshFromShape(Shape=sh, LinearDeflection=0.1, AngularDeflection=0.3).write(os.path.join(PODGLAD, nm))

bb = asm.BoundBox
print("WYNIK zlozenie: %.1f x %.1f x %.1f mm | modul W=%.2f D=%.1f | podzialka %.2f, przerwa %.2f | prety y=%.1f i %.1f | dlugosc preta %.0f-%.0f mm | wysokosc na telefon %.1f mm" % (
    bb.XLength, bb.YLength, bb.ZLength, W, D, PODZIALKA, PRZERWA, PRETY_Y[0], PRETY_Y[1],
    2 * (half + POLICZEK - GNIAZDO_NAKRETKI) + 10.0, 2 * (half + POLICZEK), WYS_U * U - PODSTAWA))
