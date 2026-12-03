"""Stojak rack 19" na telefony/tablety (device farm) z miejscem na hub USB.

Uruchom:  /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd stojak.py
Wynik (w tym samym katalogu):
  modul.stl          - segment grzebienia, drukuj 3 szt. (podstawa na stole)
  ucho-prawe.stl     - ucho rack z okraglymi gniazdami na nakretki (plasko, wewnetrzna strona na stole)
  ucho-lewe.stl      - ucho rack z szesciokatnymi gniazdami (nakretka nie obraca sie)
  zlozenie.step      - calosc zlozona (do podgladu / dalszej edycji)

Skladanie: ucho-lewe + 3 moduly + ucho-prawe nawleczone na 2 prety M6.
Uklad modulu: X = szerokosc szafy, Y = glebokosc (0 = front), Z = gora.
"""
import math
import os

import FreeCAD as App
import Part
import MeshPart

V = App.Vector

# ---- parametry (mm) -------------------------------------------------------
# szafa 19"
RACK_OTWOR = 450.0          # swiatlo miedzy szynami
RACK_PANEL = 482.6          # szerokosc panelu
RACK_ROZSTAW = 465.1        # rozstaw otworow montazowych
U = 44.45
WYS_U = 3                   # wysokosc uszu w U (2U stojak + 1U na wyjmowanie telefonow)

# segmenty
LICZBA_MODULOW = 3
LUZ_BOCZNY = 2.0            # luz miedzy uchem a szyna, na strone
POLICZEK = 10.0             # grubosc bocznej scianki ucha
W = (RACK_OTWOR - 2 * LUZ_BOCZNY - 2 * POLICZEK) / LICZBA_MODULOW   # szerokosc modulu

# grzebien
SZCZELINY = 5               # liczba rzedow (kazdy: 2 telefony albo tablet + telefon)
SZCZELINA = 14.0            # szerokosc szczeliny (telefon w etui do ~13 mm)
PODZIALKA = 28.0            # odstep miedzy rzedami (zeby wejsc palcami)
POCHYLENIE = 10.0           # odchylenie telefonow do tylu, stopnie
PODSTAWA = 4.0              # grubosc plyty
WYS_GRZEBIENIA = 30.0       # gora przegrod nad stolem
DNO_SZCZELINY = 6.5         # wysokosc przedniej krawedzi dna szczeliny
KANAL = 24.0                # szerokosc kanalu kablowego przez srodek modulu

# listwy z pretami
PRET = 6.0                  # M6
OTWOR_PRETA = 6.6
LISTWA_PRZOD = 24.0         # glebokosc przedniej listwy
LISTWA_TYL = 18.0
LISTWA_WYS = 18.0
PRET_Z = 9.0
PRET_Y_PRZOD = 14.0

# hub (Savio AK-88: 120 x 53 x 19)
HUB_DL, HUB_SZER, HUB_WYS = 120.0, 53.0, 19.0
HUB_LUZ = 1.5

# ucho
KOLNIERZ = 6.0              # grubosc kolnierza przykrecanego do szyny
GNIAZDO_NAKRETKI = 6.0      # glebokosc gniazda na nakretke M6
# ---------------------------------------------------------------------------

OUT = os.path.dirname(os.path.abspath(__file__))

Y_GRZEBIEN = LISTWA_PRZOD - 2.0                       # poczatek bloku grzebienia
Y_SZCZ0 = LISTWA_PRZOD + 6.0                          # przednia krawedz pierwszej szczeliny
Y_KORYTO = Y_SZCZ0 + (SZCZELINY - 1) * PODZIALKA + SZCZELINA + 10.0   # koniec grzebienia = poczatek koryta huba
KORYTO = HUB_SZER + HUB_LUZ
Y_LISTWA_TYL = Y_KORYTO + KORYTO
D = Y_LISTWA_TYL + LISTWA_TYL                          # glebokosc calkowita
PRET_Y_TYL = Y_LISTWA_TYL + LISTWA_TYL / 2.0 + 2.0
WYS_UCHA = WYS_U * U - 0.85
PRET_Y_TYL = min(PRET_Y_TYL, D - 8.5)


def slot_cut(x0, length, yp, width=SZCZELINA, height=70.0):
    b = Part.makeBox(length, width, height, V(x0, 0, 0))
    b.rotate(V(0, 0, 0), V(1, 0, 0), -POCHYLENIE)
    b.translate(V(0, yp, DNO_SZCZELINY))
    return b


def rod_holes(x0, length):
    return [Part.makeCylinder(OTWOR_PRETA / 2.0, length, V(x0, y, PRET_Z), V(1, 0, 0))
            for y in (PRET_Y_PRZOD, PRET_Y_TYL)]


def build_module():
    m = Part.makeBox(W, D, PODSTAWA)
    m = m.fuse(Part.makeBox(W, LISTWA_PRZOD, LISTWA_WYS))
    m = m.fuse(Part.makeBox(W, LISTWA_TYL, LISTWA_WYS, V(0, Y_LISTWA_TYL, 0)))
    m = m.fuse(Part.makeBox(W, Y_KORYTO - Y_GRZEBIEN, WYS_GRZEBIENIA - PODSTAWA, V(0, Y_GRZEBIEN, PODSTAWA)))
    for i in range(SZCZELINY):
        m = m.cut(slot_cut(-1, W + 2, Y_SZCZ0 + i * PODZIALKA))
    # kanal kablowy: przez przegrody i tylna scianke grzebienia, przednia scianka zostaje
    m = m.cut(Part.makeBox(KANAL, Y_KORYTO - Y_SZCZ0 + 2.0, 60, V(W / 2 - KANAL / 2, Y_SZCZ0 - 0.5, PODSTAWA)))
    # niskie progi ustalajace hub wzdluz koryta (nie zaslaniaja gniazd na krotkim boku)
    for s in (-1, 1):
        x = W / 2 + s * (HUB_DL / 2 + 0.6) - (2.0 if s < 0 else 0.0)
        m = m.fuse(Part.makeBox(2.0, KORYTO, 2.5, V(x, Y_KORYTO, PODSTAWA)))
    for h in rod_holes(-1, W + 2):
        m = m.cut(h)
    m = m.removeSplitter()
    assert m.isValid() and len(m.Solids) == 1
    return m


def build_ear(hex_pocket):
    """Prawe ucho w ukladzie lokalnym: x=0 to strona wewnetrzna (styk z modulem), +x na zewnatrz."""
    prof = [V(0, 0, 0), V(0, D, 0), V(0, D, 36), V(0, 26, WYS_UCHA), V(0, 0, WYS_UCHA), V(0, 0, 0)]
    e = Part.Face(Part.makePolygon(prof)).extrude(V(POLICZEK, 0, 0))
    kol_szer = RACK_PANEL / 2.0 - (LICZBA_MODULOW * W / 2.0)
    e = e.fuse(Part.makeBox(kol_szer, KOLNIERZ, WYS_UCHA))
    # otwory fasolkowe na sruby rack
    xh = RACK_ROZSTAW / 2.0 - LICZBA_MODULOW * W / 2.0
    zs = []
    for u in (0, WYS_U - 1):
        zs += [u * U + 6.35 - 0.425, u * U + 38.1 - 0.425]
    for z in sorted(set(zs)):
        for dx in (-1.75, 1.75):
            e = e.cut(Part.makeCylinder(3.4, KOLNIERZ + 2, V(xh + dx, -1, z), V(0, 1, 0)))
        e = e.cut(Part.makeBox(3.5, KOLNIERZ + 2, 6.8, V(xh - 1.75, -1, z - 3.4)))
    for h in rod_holes(-1, POLICZEK + 2):
        e = e.cut(h)
    for y in (PRET_Y_PRZOD, PRET_Y_TYL):
        x0 = POLICZEK - GNIAZDO_NAKRETKI
        if hex_pocket:
            r = 10.3 / math.sqrt(3)   # nakretka M6: 10 mm pod klucz + luz
            pts = [V(x0, y + r * math.cos(math.radians(a)), PRET_Z + r * math.sin(math.radians(a)))
                   for a in range(0, 361, 60)]
            e = e.cut(Part.Face(Part.makePolygon(pts)).extrude(V(GNIAZDO_NAKRETKI + 1, 0, 0)))
        else:
            e = e.cut(Part.makeCylinder(7.6, GNIAZDO_NAKRETKI + 1, V(x0, y, PRET_Z), V(1, 0, 0)))
    e = e.removeSplitter()
    assert e.isValid() and len(e.Solids) == 1
    return e


def write_stl(shape, name):
    mesh = MeshPart.meshFromShape(Shape=shape, LinearDeflection=0.05, AngularDeflection=0.2)
    mesh.write(os.path.join(OUT, name))
    bb = shape.BoundBox
    print("WYNIK %-16s %6.1f x %6.1f x %6.1f mm | %6.1f cm3" % (name, bb.XLength, bb.YLength, bb.ZLength, shape.Volume / 1000.0))


modul = build_module()
ucho_p = build_ear(False)
ucho_l = build_ear(True).mirror(V(0, 0, 0), V(1, 0, 0))

write_stl(modul, "modul.stl")
# uszy w orientacji do druku: strona wewnetrzna na stole
p = ucho_p.copy(); p.rotate(V(0, 0, 0), V(0, 1, 0), -90)
l = ucho_l.copy(); l.rotate(V(0, 0, 0), V(0, 1, 0), 90)
write_stl(p, "ucho-prawe.stl")
write_stl(l, "ucho-lewe.stl")

# zlozenie
half = LICZBA_MODULOW * W / 2.0
parts = []
for i in range(LICZBA_MODULOW):
    c = modul.copy(); c.translate(V(-half + i * W, 0, 0)); parts.append(c)
c = ucho_p.copy(); c.translate(V(half, 0, 0)); parts.append(c)
c = ucho_l.copy(); c.translate(V(-half, 0, 0)); parts.append(c)
asm = Part.makeCompound(parts)
asm.exportStep(os.path.join(OUT, "zlozenie.step"))

# atrapy do podgladu (telefony + hub) - tylko jesli podano katalog
PODGLAD = os.environ.get("STOJAK_PODGLAD")
if PODGLAD:
    ph = []
    for i in range(3):
        for x0 in (-half + 8, half - 8 - 165):
            ph.append(slot_cut(x0, 165, Y_SZCZ0 + i * PODZIALKA + 2.0, width=9.0, height=78.0))
    ph.append(Part.makeBox(HUB_DL, HUB_SZER, HUB_WYS, V(-HUB_DL / 2, Y_KORYTO + HUB_LUZ / 2, PODSTAWA)))
    for nm, sh in (("asm.stl", asm), ("mock.stl", Part.makeCompound(ph))):
        MeshPart.meshFromShape(Shape=sh, LinearDeflection=0.1, AngularDeflection=0.3).write(os.path.join(PODGLAD, nm))

bb = asm.BoundBox
print("WYNIK zlozenie: %.1f x %.1f x %.1f mm | modul W=%.2f | glebokosc D=%.1f | prety: y=%.1f i y=%.1f, z=%.1f | dlugosc preta %.0f-%.0f mm" % (
    bb.XLength, bb.YLength, bb.ZLength, W, D, PRET_Y_PRZOD, PRET_Y_TYL, PRET_Z,
    2 * (half + POLICZEK - GNIAZDO_NAKRETKI) + 2 * 5.0, 2 * (half + POLICZEK)))
