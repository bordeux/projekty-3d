"""Stojak rack 19" 2U na telefony wsuwane od przodu jak kasety/dyski, cofniete w glab szafy,
z hubem USB z przodu posrodku (lezy wzdluz glebokosci, portami do gory).

Uruchom:  /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd stojak.py
Wynik (w tym samym katalogu):
  modul-telefony.stl - segment z 4 kieszeniami, drukuj 2 szt. (podstawa na stole) - lewy i prawy
  modul-hub.stl      - segment srodkowy: hub z przodu + po jednej kieszeni z bokow, drukuj 1 szt.
  ucho-prawe.stl   - ucho rack, okragle gniazda na nakretki (plasko, wewnetrzna strona na stole)
  ucho-lewe.stl    - ucho rack, szesciokatne gniazda (nakretka sie nie obraca)
  zlozenie.step    - calosc zlozona

Skladanie: ucho-lewe + 3 moduly + ucho-prawe na 3 pretach M6: jeden z przodu (w progu pod
telefonami) i dwa z tylu, za telefonami.
Uklad: X = szerokosc szafy, Y = glebokosc (0 = front), Z = gora.
Telefon stoi na dluzszym boku, gniazdem USB do przodu. Kable z huba biegna rowkiem w przednim
progu i sa przytrzymywane zaczepami miedzy kieszeniami.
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
KIESZENIE = 4               # kieszeni na modul bocznym (2 x 4 + 2 w srodkowym = 10 telefonow)
COFNIECIE = 25.0            # o ile kieszenie sa cofniete od frontu szafy
SZCZELINA = 14.0            # szerokosc kieszeni (telefon w etui do ~13 mm)
SCIANKA = 3.0               # grubosc scianek kieszeni
WYS_SCIANKI = 40.0          # wysokosc scianek nad podstawa
DL_KIESZENI = 155.0         # dlugosc prowadzenia; telefon 160+ mm wystaje z przodu do chwytu
PODSTAWA = 4.0
PODZIALKA = W / KIESZENIE
PRZERWA = PODZIALKA - SZCZELINA - 2 * SCIANKA   # wolna przestrzen miedzy kieszeniami (palce, powietrze)

# przedni prog z pretem: telefony wjezdzaja po nim i stoja na podniesionym dnie kieszeni
PROG_WYS = 9.8              # wysokosc progu = poziom dna kieszeni
PROG_GL = 22.0              # glebokosc progu
PRET_PRZOD_Y = 14.5         # za kolnierzem ucha, zeby dalo sie dokrecic nakretke
PRET_PRZOD_Z = 5.2

# rowek na kable w przednim progu (przed pretem) + zaczepy miedzy kieszeniami
ROWEK_Y0 = 2.0              # grubosc przedniej krawedzi rowka
ROWEK_Y1 = 9.2              # tyl rowka (2 mm scianki do otworu preta)
ROWEK_DNO = 2.0             # grubosc dna pod rowkiem
SZPARA_KABLA = 3.4          # szczelina zaczepu, przez ktora wciska sie kabel
ZACZEP_SZER = 10.0          # szerokosc zaczepu (wzdluz X)

# listwy z pretami z tylu
OTWOR_PRETA = 6.6
LISTWA = 16.0
LISTWA_WYS = 18.0           # przednia listwa jest tez ogranicznikiem telefonu
PRET_Z = 9.0

STREFA_KABLI = 33.5         # odstep miedzy listwami (rozstaw pretow = sztywnosc na skrecanie)

# hub (Savio AK-88: 120 x 53 x 19), lezy plasko portami do gory, dluzszym bokiem w glab
HUB_DL, HUB_SZER, HUB_WYS = 120.0, 53.0, 19.0
HUB_LUZ = 1.5

# ucho
KOLNIERZ = 6.0
GNIAZDO_NAKRETKI = 6.0
GNIAZDO_KLUCZA_D = 17.5     # srednica okraglego gniazda w prawym uchu (miejsce na nasadke 10 mm)
# ---------------------------------------------------------------------------

OUT = os.path.dirname(os.path.abspath(__file__))

Y_LISTWA_A = COFNIECIE + DL_KIESZENI
KORYTO = HUB_SZER + HUB_LUZ
Y_LISTWA_B = Y_LISTWA_A + LISTWA + STREFA_KABLI
D = Y_LISTWA_B + LISTWA
PRETY_Y = (Y_LISTWA_A + LISTWA / 2.0, Y_LISTWA_B + LISTWA / 2.0)
PRETY = [(PRET_PRZOD_Y, PRET_PRZOD_Z), (PRETY_Y[0], PRET_Z), (PRETY_Y[1], PRET_Z)]   # (y, z)
assert COFNIECIE >= PROG_GL
WYS_UCHA = WYS_U * U - 0.85
assert D <= 250, "modul nie zmiesci sie na stole 256 mm (D=%.1f)" % D
assert PRZERWA >= 10, "za ciasno miedzy kieszeniami"


def rod_holes(x0, length):
    return [Part.makeCylinder(OTWOR_PRETA / 2.0, length, V(x0, y, z), V(1, 0, 0)) for y, z in PRETY]


def slot_x(i):
    return PRZERWA / 2.0 + SCIANKA + i * PODZIALKA


def build_module(hub=False):
    m = Part.makeBox(W, D, PODSTAWA)
    m = m.fuse(Part.makeBox(W, LISTWA, LISTWA_WYS, V(0, Y_LISTWA_A, 0)))
    m = m.fuse(Part.makeBox(W, LISTWA, LISTWA_WYS, V(0, Y_LISTWA_B, 0)))
    m = m.fuse(Part.makeBox(W, PROG_GL, PROG_WYS))                      # przedni prog z pretem
    for i in range(KIESZENIE):
        if hub and 0 < i < KIESZENIE - 1:
            continue                      # srodek modulu zajmuje hub
        xs = slot_x(i)
        for x in (xs - SCIANKA, xs + SZCZELINA):
            m = m.fuse(Part.makeBox(SCIANKA, DL_KIESZENI, WYS_SCIANKI, V(x, COFNIECIE, PODSTAWA)))
        # dno kieszeni na wysokosci progu: telefon wsuwa sie gladko, bez uskoku
        m = m.fuse(Part.makeBox(SZCZELINA + 2 * SCIANKA, Y_LISTWA_A - PROG_GL, PROG_WYS - PODSTAWA,
                                V(xs - SCIANKA, PROG_GL, PODSTAWA)))
        # lejek ulatwiajacy trafienie telefonem w kieszen
        for pts in ([(xs - 2, -0.01), (xs + 0.01, -0.01), (xs + 0.01, 7)],
                    [(xs + SZCZELINA - 0.01, -0.01), (xs + SZCZELINA + 2, -0.01), (xs + SZCZELINA - 0.01, 7)]):
            p = [V(x, y + COFNIECIE, PROG_WYS) for x, y in pts]
            m = m.cut(Part.Face(Part.makePolygon(p + [p[0]])).extrude(V(0, 0, WYS_SCIANKI + 1)))
    # rowek na kable przez cala szerokosc progu; telefon przejezdza nad nim
    m = m.cut(Part.makeBox(W + 2, ROWEK_Y1 - ROWEK_Y0, PROG_WYS, V(-1, ROWEK_Y0, ROWEK_DNO)))
    wolne = []                            # srodki przerw miedzy kieszeniami -> tam zaczepy
    for i in range(KIESZENIE):
        if hub and 0 < i < KIESZENIE - 1:
            continue
        xs = slot_x(i)
        # sfazowanie tylnej krawedzi rowka na wjezdzie do kieszeni
        f = [V(xs - SCIANKA, ROWEK_Y1 - 0.01, PROG_WYS - 1.5), V(xs - SCIANKA, ROWEK_Y1 - 0.01, PROG_WYS + 0.01),
             V(xs - SCIANKA, ROWEK_Y1 + 1.5, PROG_WYS + 0.01)]
        m = m.cut(Part.Face(Part.makePolygon(f + [f[0]])).extrude(V(SZCZELINA + 2 * SCIANKA, 0, 0)))
    if hub:
        wolne = [PODZIALKA, W - PODZIALKA]
    else:
        wolne = [i * PODZIALKA for i in range(1, KIESZENIE)]
    wys = ROWEK_Y1 - ROWEK_Y0 - SZPARA_KABLA          # wysieg haczyka = wysokosc skosu 45 st.
    for xc in wolne:
        x = xc - ZACZEP_SZER / 2.0
        hak = [V(x, ROWEK_Y1, PROG_WYS), V(x, ROWEK_Y1 - wys, PROG_WYS + wys), V(x, ROWEK_Y1 - wys, PROG_WYS + wys + 1.8),
               V(x, ROWEK_Y1 + 2.8, PROG_WYS + wys + 1.8), V(x, ROWEK_Y1 + 2.8, PROG_WYS)]
        m = m.fuse(Part.Face(Part.makePolygon(hak + [hak[0]])).extrude(V(ZACZEP_SZER, 0, 0)))
        m = m.fuse(Part.makeBox(ZACZEP_SZER, ROWEK_Y0, wys, V(x, 0, PROG_WYS)))     # slupek z przodu
    if hub:
        # gniazdo huba: z przodu, dluzszym bokiem w glab; krotki bok z zasilaniem i wejsciem USB patrzy do tylu
        x0 = W / 2 - KORYTO / 2
        # z przodu hub opiera sie o prog z pretem
        for x in (x0 - 2.0, x0 + KORYTO):                       # boczne zebra
            m = m.fuse(Part.makeBox(2.0, HUB_DL + 3.2, 7.0, V(x, PROG_GL, PODSTAWA)))
        m = m.fuse(Part.makeBox(KORYTO + 4.0, 2.0, 2.5, V(x0 - 2.0, PROG_GL + HUB_DL + 1.2, PODSTAWA)))  # niski prog z tylu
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
    x0 = POLICZEK - GNIAZDO_NAKRETKI
    for y, z in PRETY:
        if hex_pocket:
            r = 10.3 / math.sqrt(3)
            pts = [V(x0, y + r * math.cos(math.radians(a)), z + r * math.sin(math.radians(a)))
                   for a in range(0, 361, 60)]
            e = e.cut(Part.Face(Part.makePolygon(pts)).extrude(V(GNIAZDO_NAKRETKI + 1, 0, 0)))
        else:
            e = e.cut(Part.makeCylinder(GNIAZDO_KLUCZA_D / 2.0, GNIAZDO_NAKRETKI + 1, V(x0, y, z), V(1, 0, 0)))
    e = e.removeSplitter()
    assert e.isValid() and len(e.Solids) == 1
    return e


def write_stl(shape, name):
    MeshPart.meshFromShape(Shape=shape, LinearDeflection=0.05, AngularDeflection=0.2).write(os.path.join(OUT, name))
    bb = shape.BoundBox
    print("WYNIK %-16s %6.1f x %6.1f x %6.1f mm | %6.1f cm3" % (name, bb.XLength, bb.YLength, bb.ZLength, shape.Volume / 1000.0))


modul = build_module()
modul_hub = build_module(hub=True)
ucho_p = build_ear(False)
ucho_l = build_ear(True).mirror(V(0, 0, 0), V(1, 0, 0))

write_stl(modul, "modul-telefony.stl")
write_stl(modul_hub, "modul-hub.stl")
p = ucho_p.copy(); p.rotate(V(0, 0, 0), V(0, 1, 0), -90)
l = ucho_l.copy(); l.rotate(V(0, 0, 0), V(0, 1, 0), 90)
write_stl(p, "ucho-prawe.stl")
write_stl(l, "ucho-lewe.stl")

half = LICZBA_MODULOW * W / 2.0
parts = []
for i in range(LICZBA_MODULOW):
    c = (modul_hub if i == 1 else modul).copy(); c.translate(V(-half + i * W, 0, 0)); parts.append(c)
c = ucho_p.copy(); c.translate(V(half, 0, 0)); parts.append(c)
c = ucho_l.copy(); c.translate(V(-half, 0, 0)); parts.append(c)
asm = Part.makeCompound(parts)
asm.exportStep(os.path.join(OUT, "zlozenie.step"))

PODGLAD = os.environ.get("STOJAK_PODGLAD")
if PODGLAD:
    ph = []
    for k in (0, 1, 2, 4, 8, 9):     # 6 atrap telefonow 162 x 9 x 78 mm
        x = -half + (k // KIESZENIE) * W + slot_x(k % KIESZENIE) + 2.5
        ph.append(Part.makeBox(9, 162, 76, V(x, Y_LISTWA_A - 162, PROG_WYS)))
    ph.append(Part.makeBox(HUB_SZER, HUB_DL, HUB_WYS, V(-HUB_SZER / 2, PROG_GL + 0.6, PODSTAWA)))
    for nm, sh in (("asm.stl", asm), ("mock.stl", Part.makeCompound(ph))):
        MeshPart.meshFromShape(Shape=sh, LinearDeflection=0.1, AngularDeflection=0.3).write(os.path.join(PODGLAD, nm))

bb = asm.BoundBox
print("WYNIK zlozenie: %.1f x %.1f x %.1f mm | modul W=%.2f D=%.1f | podzialka %.2f, przerwa %.2f | cofniecie %.0f | prety y=%.1f, %.1f i %.1f | dlugosc preta %.0f-%.0f mm | wysokosc na telefon %.1f mm" % (
    bb.XLength, bb.YLength, bb.ZLength, W, D, PODZIALKA, PRZERWA, COFNIECIE, PRET_PRZOD_Y, PRETY_Y[0], PRETY_Y[1],
    2 * (half + POLICZEK - GNIAZDO_NAKRETKI) + 10.0, 2 * (half + POLICZEK), WYS_U * U - 0.4 - PROG_WYS))
