"""Polka rack 19" 2U z rowkami "jaskolczy ogon" w blacie. Moduly wsuwa sie od przodu w rowki.

Cztery czesci nawleczone na trzy prety gwintowane M6 przez cala szerokosc (jak stojak na telefony):
ucho lewe + blat lewy + blat prawy + ucho prawe. Na kazdym styku pioro i wpust ustawiaja czesci
w jednej plaszczyznie. Rowki maja 40 mm od frontu (koniec rowka zatrzymuje modul), dalej blat
jest podziurkowany w plaster miodu.

Uruchom:  /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd polka.py
Wynik: blat-lewy.stl, blat-prawy.stl (do gory dnem, gorna powierzchnia na stole, jak w pliku), ucho-lewe.stl, ucho-prawe.stl (na plasko, jak w pliku),
       wpust-test.stl (probka spodu modulu), polka.step (calosc zlozona). Wszystko bez podpor.
Uklad: X = szerokosc szafy (0 = lewa krawedz panelu), Y = glebokosc (0 = front), Z = gora.
"""
import math
import os

import FreeCAD as App
import Part
import MeshPart

V = App.Vector

# ---- parametry (mm) -------------------------------------------------------
PANEL = 482.6
U = 44.45
WYS = 2 * U - 0.85          # wysokosc ucha (2U)
GL = 200.0                  # glebokosc polki od frontu
BLAT = 14.0                 # grubosc blatu (rowek 4 + 10 pod nim na prety)
USZKO = (PANEL - 450.0) / 2.0 + 2.0   # kolnierz: od krawedzi panelu do 2 mm za szyna
OTWOR_X = (PANEL - 465.1) / 2.0       # os otworow szyny od krawedzi panelu
KOLNIERZ = 6.0              # grubosc kolnierza ucha
SCIANKA_TYL_WYS = 24.0      # wysokosc scianki ucha przy tylnej krawedzi
# rowki: ten sam profil co zlacze w uchwycie switcha
PODZIALKA = 25.0            # rozstaw rowkow; rowek wypada tez na kazdym styku czesci (dzielony)
ROWKOW_NA_BLAT = 8          # rowki po kazdej stronie srodkowego; blat ma (ROWKOW_NA_BLAT + 0.5) * PODZIALKA
JO_SZYJKA, JO_GLOWA, JO_GL = 5.0, 8.0, 4.0   # szerokosc przy powierzchni, w glebi, glebokosc
JO_LUZ = 0.2                # luz wpustu modulu na strone
ROWEK_DL = 40.0             # dlugosc rowkow od frontu; koniec rowka jest ogranicznikiem modulu
# pioro i wpust na stykach, skosy 45 stopni - drukuja sie bez podpor
PIORO_Z0, PIORO_Z1 = 2.0, 8.0         # wysokosc piora u nasady
PIORO_WYS = 2.0                       # o ile wystaje
PIORO_Y0, PIORO_Y1 = 25.0, GL - 25.0  # miedzy pretami; konce piora ustawiaja czesci takze w glab
PIORO_LUZ = 0.15
# trzy prety gwintowane M6 przez cala szerokosc, pod rowkami; nakretki schowane w uszach
PRETY_Y = (14.5, 104.0, GL - 6.0)  # przedni tuz za kolnierzem, srodkowy, tylny przy tylnej krawedzi
PRET_Z = 5.5
OTWOR_PRETA = 6.6
GNIAZDO_NAKRETKI = 6.0      # glebokosc gniazda od zewnetrznej strony ucha
GNIAZDO_SZESC = 10.4        # lewe ucho: szesciokat pod klucz (nakretka sie nie obraca)
GNIAZDO_KLUCZA_D = 16.0     # prawe ucho: okragle gniazdo na nasadke 10 mm
# odchudzenie blatu: pelna grubosc tylko tam, gdzie sa prety, rowki i styki; reszta to cienki panel
PANEL_GR = 4.0              # grubosc panelu miedzy belkami (plaster miodu)
PAS_PRZOD = 25.0            # pelny pas z przodu (przedni pret)
PRZOD_GR = 7.0              # grubosc pod reszta rowkow (rowek 4 + 3 dna)
BELKA_SR = 16.0             # szerokosc belki nad srodkowym pretem
BELKA_TYL = 13.0            # szerokosc belki nad tylnym pretem
ZEBRO_KRAW = 6.0            # zebra wzdluz stykow (niosa pioro / wpust)
# plaster miodu w panelu
HEX = 10.0                  # rozmiar oczka (pod klucz)
HEX_ZEBRO = 3.0             # zebro miedzy oczkami
HEX_MARG = 3.0              # pelny brzeg panelu przy belkach i zebrach
OKNO_UCHA = 0.0             # szerokosc ramy dookola okna w sciance ucha (0 = bez okna, pelna scianka)
# ---------------------------------------------------------------------------

OUT = os.path.dirname(os.path.abspath(__file__))
C = PANEL / 2.0
W = (ROWKOW_NA_BLAT + 0.5) * PODZIALKA      # szerokosc jednego blatu
X0 = C - W                                  # styk ucho / blat
SCIANKA = X0 - USZKO                        # grubosc scianki ucha
assert SCIANKA - GNIAZDO_NAKRETKI >= 4.0
PRET_MAX = PANEL - 2 * USZKO
PRET_MIN = PANEL - 2 * (USZKO + GNIAZDO_NAKRETKI) + 2 * 5.0


def jaskolka(xc, ztop, y0, dl, luz=0.0):
    """Profil rowka (luz=0) albo wpustu modulu (luz>0) ponizej plaszczyzny ztop, wzdluz Y."""
    a, g, d = JO_SZYJKA / 2 - luz, JO_GLOWA / 2 - luz, JO_GL - luz
    e = 0.01 if luz == 0.0 else 0.0
    p = [V(xc - a, y0, ztop + e), V(xc - g, y0, ztop - d), V(xc + g, y0, ztop - d), V(xc + a, y0, ztop + e)]
    return Part.Face(Part.makePolygon(p + [p[0]])).extrude(V(0, dl, 0))


def pioro(x, luz=0.0):
    """Pioro wystajace w +X z plaszczyzny x (luz=0) albo bryla do wyciecia wpustu (luz>0)."""
    z0, z1, w = PIORO_Z0 - 1.4 * luz, PIORO_Z1 + 1.4 * luz, PIORO_WYS + luz
    e = 0.01 if luz else 0.0
    q = [V(x - e, PIORO_Y0 - luz, z0 - e), V(x + w, PIORO_Y0 - luz, z0 + w), V(x + w, PIORO_Y0 - luz, z1 - w), V(x - e, PIORO_Y0 - luz, z1 + e)]
    return Part.Face(Part.makePolygon(q + [q[0]])).extrude(V(0, PIORO_Y1 - PIORO_Y0 + 2 * luz, 0))


def prety(x0, dl):
    return [Part.makeCylinder(OTWOR_PRETA / 2.0, dl, V(x0, y, PRET_Z), V(1, 0, 0)) for y in PRETY_Y]


# ---- blaty: lewa krawedz z wpustem, prawa z piorem; rowki w siatce C + n * PODZIALKA ----
rh = HEX / math.sqrt(3)
hdx, hdy = HEX + HEX_ZEBRO, (HEX + HEX_ZEBRO) * math.sqrt(3) / 2.0
Y_ROWKI = ROWEK_DL + 6.0                               # koniec strefy rowkow
POLA = ((Y_ROWKI, PRETY_Y[1] - BELKA_SR / 2.0), (PRETY_Y[1] + BELKA_SR / 2.0, GL - BELKA_TYL))   # panele miedzy belkami
HEX_POLA = [(a + HEX_MARG + rh, b - HEX_MARG - rh) for a, b in POLA]
ROWKI = [C + k * PODZIALKA for k in range(-ROWKOW_NA_BLAT, ROWKOW_NA_BLAT + 1)]


def blat(xa, lewy):
    b = Part.makeBox(W, GL, BLAT, V(xa, 0, 0))
    for xc in ROWKI:
        if xa - 0.01 <= xc <= xa + W + 0.01:
            b = b.cut(jaskolka(xc, BLAT, -1.0, ROWEK_DL + 1.0))
    # oczka wierzcholkiem w strone Y, co drugi rzad przesuniety o pol podzialki
    hxa, hxb = xa + ZEBRO_KRAW + HEX_MARG + HEX / 2, xa + W - ZEBRO_KRAW - HEX_MARG - HEX / 2
    n0 = int((hxb - hxa) / hdx) + 1
    hexy = []
    for ya, yb in HEX_POLA:
        rows = int((yb - ya) / hdy) + 1
        oy = ya + ((yb - ya) - (rows - 1) * hdy) / 2.0
        for j in range(rows):
            ox = hxa + ((hxb - hxa) - (n0 - 1) * hdx) / 2.0 + (hdx / 2.0 if j % 2 else 0.0)
            for i in range(n0 - (j % 2)):
                cx, cy = ox + i * hdx, oy + j * hdy
                pts = [V(cx + rh * math.sin(math.radians(a)), cy + rh * math.cos(math.radians(a)), -1) for a in range(0, 361, 60)]
                hexy.append(Part.Face(Part.makePolygon(pts)).extrude(V(0, 0, BLAT + 2)))
    assert hexy[0].distToShape(hexy[1])[0] > HEX_ZEBRO - 0.01 and hexy[0].distToShape(hexy[n0])[0] > HEX_ZEBRO - 0.01
    b = b.cut(Part.makeCompound(hexy))
    # wybrania od spodu: zostaja belki nad pretami, zebra przy stykach i cienki panel u gory
    wx, wl = xa + ZEBRO_KRAW, W - 2 * ZEBRO_KRAW
    for ya, yb in POLA:
        b = b.cut(Part.makeBox(wl, yb - ya, BLAT - PANEL_GR + 1, V(wx, ya, -1)))
    b = b.cut(Part.makeBox(wl, Y_ROWKI - PAS_PRZOD + 0.01, BLAT - PRZOD_GR + 1, V(wx, PAS_PRZOD, -1)))
    b = b.fuse(pioro(xa + W))
    if lewy:      # od strony ucha pioro (ucho ma wpust, zeby dalo sie je drukowac na plasko)
        b = b.fuse(pioro(xa).mirror(V(xa, 0, 0), V(1, 0, 0)))
    else:
        b = b.cut(pioro(xa, PIORO_LUZ))
    for c in prety(xa - 10, W + 20):      # po piorach: srodkowy pret przechodzi przez pioro
        b = b.cut(c)
    return b.removeSplitter(), len(hexy)


blat_l, n_hex = blat(X0, True)
blat_p, _ = blat(C, False)

# ---- uszy: kolnierz 2U + scianka-wspornik; oba z wpustem, drukowane na plasko wewnetrzna strona na stole ----
e = Part.makeBox(X0, KOLNIERZ, WYS)
p = [V(USZKO, 0, 0), V(USZKO, GL, 0), V(USZKO, GL, SCIANKA_TYL_WYS), V(USZKO, 30, WYS), V(USZKO, 0, WYS)]
e = e.fuse(Part.Face(Part.makePolygon(p + [p[0]])).extrude(V(SCIANKA, 0, 0)))
for z in (6.35, 38.1, U + 6.35, U + 38.1):                                          # otwory fasolkowe
    z -= 0.425
    for ddx in (-1.75, 1.75):
        e = e.cut(Part.makeCylinder(3.4, KOLNIERZ + 2, V(OTWOR_X + ddx, -1, z), V(0, 1, 0)))
    e = e.cut(Part.makeBox(3.5, KOLNIERZ + 2, 6.8, V(OTWOR_X - 1.75, -1, z - 3.4)))
for c in prety(USZKO - 1, SCIANKA + 2):
    e = e.cut(c)
if OKNO_UCHA > 0:                                    # trojkatne okno w sciance: zostaje rama (kratownica)
    zd, yp = BLAT + 4.0, KOLNIERZ + OKNO_UCHA        # dolny pas z pretami i wpustem zostaje pelny
    nach = (WYS - SCIANKA_TYL_WYS) / (GL - 30.0)
    zs = lambda y: WYS - nach * (y - 30.0) - OKNO_UCHA * math.sqrt(1 + nach * nach)   # wewnetrzna krawedz gornego pasa
    zg = WYS - OKNO_UCHA
    q = [V(USZKO - 1, yp, zd), V(USZKO - 1, yp, min(zg, zs(yp))), V(USZKO - 1, 30.0 + (zs(30.0) - zg) / nach, zg),
         V(USZKO - 1, 30.0 + (zs(30.0) - zd) / nach, zd)]
    e = e.cut(Part.Face(Part.makePolygon(q + [q[0]])).extrude(V(SCIANKA + 2, 0, 0)))
rc = GNIAZDO_SZESC / math.sqrt(3)
ucho_l, ucho_p = e, e
for y in PRETY_Y:
    # gniazda otwarte w dol (do spodu ucha), zeby nie zostawala cienka skorka pod nakretka
    pts = [V(USZKO - 1, y + rc * math.cos(math.radians(a)), PRET_Z + rc * math.sin(math.radians(a))) for a in range(0, 361, 60)]
    ucho_l = ucho_l.cut(Part.Face(Part.makePolygon(pts)).extrude(V(GNIAZDO_NAKRETKI + 1, 0, 0)))
    ucho_l = ucho_l.cut(Part.makeBox(GNIAZDO_NAKRETKI + 1, GNIAZDO_SZESC, PRET_Z + 1, V(USZKO - 1, y - GNIAZDO_SZESC / 2, -1)))
    ucho_p = ucho_p.cut(Part.makeCylinder(GNIAZDO_KLUCZA_D / 2.0, GNIAZDO_NAKRETKI + 1, V(USZKO - 1, y, PRET_Z), V(1, 0, 0)))
    ucho_p = ucho_p.cut(Part.makeBox(GNIAZDO_NAKRETKI + 1, GNIAZDO_KLUCZA_D, PRET_Z + 1, V(USZKO - 1, y - GNIAZDO_KLUCZA_D / 2, -1)))
ucho_l = ucho_l.cut(pioro(X0, PIORO_LUZ).mirror(V(X0, 0, 0), V(1, 0, 0))).removeSplitter()
ucho_p = ucho_p.removeSplitter().mirror(V(C, 0, 0), V(1, 0, 0)).cut(pioro(X0 + 2 * W, PIORO_LUZ)).removeSplitter()

czesci = [ucho_l, blat_l, blat_p, ucho_p]
for s in czesci:
    assert s.isValid() and len(s.Solids) == 1
for i in range(4):
    for k in range(i + 1, 4):
        assert czesci[i].common(czesci[k]).Volume < 1e-6
for c in prety(USZKO - 1, PRET_MAX + 2):              # otwory na prety musza byc drozne na calej szerokosci
    for s in czesci:
        assert s.common(c).Volume < 1e-6
for s in czesci:
    assert s.BoundBox.XLength < 250 and s.BoundBox.YLength < 250

# probka spodu modulu: plytka z dwoma wpustami w rozstawie rowkow (wzor dla przyszlych modulow)
TEST_SZER, TEST_DL, TEST_GR = 2 * PODZIALKA, 40.0, 3.0
tx = ROWKI[4]
test = Part.makeBox(TEST_SZER, TEST_DL, TEST_GR, V(tx - PODZIALKA / 2, 0, BLAT))
for xc in (tx, tx + PODZIALKA):
    test = test.fuse(jaskolka(xc, BLAT, 0, ROWEK_DL - 0.5, JO_LUZ))
test = test.removeSplitter()
assert test.isValid() and len(test.Solids) == 1
assert test.common(blat_l).Volume < 1e-6


def stl(shape, nazwa, obrot=0, os_obrotu=V(1, 0, 0)):
    s = shape.copy()
    if obrot:
        s.rotate(V(0, 0, 0), os_obrotu, obrot)
    bb = s.BoundBox
    s.translate(V(-bb.XMin, -bb.YMin, -bb.ZMin))
    MeshPart.meshFromShape(Shape=s, LinearDeflection=0.05, AngularDeflection=0.2).write(os.path.join(OUT, nazwa))
    return s.BoundBox


bl = stl(blat_l, "blat-lewy.stl", 180, V(0, 1, 0))      # gorna powierzchnia na stole
stl(blat_p, "blat-prawy.stl", 180, V(0, 1, 0))
bu = stl(ucho_l, "ucho-lewe.stl", 90, V(0, 1, 0))
stl(ucho_p, "ucho-prawe.stl", -90, V(0, 1, 0))
bt = stl(test, "wpust-test.stl", 180)          # wpustami do gory
Part.makeCompound(czesci).exportStep(os.path.join(OUT, "polka.step"))

PODGLAD = os.environ.get("PODGLAD")
if PODGLAD:
    zl = [Part.makeCylinder(3.0, PRET_MAX - 2, V(USZKO + 1, y, PRET_Z), V(1, 0, 0)) for y in PRETY_Y]
    for nazwa, sh in (("ucho_l", ucho_l), ("blat_l", blat_l), ("blat_p", blat_p), ("ucho_p", ucho_p), ("mock", test), ("prety", Part.makeCompound(zl))):
        MeshPart.meshFromShape(Shape=sh, LinearDeflection=0.1, AngularDeflection=0.3).write(os.path.join(PODGLAD, nazwa + ".stl"))

print("WYNIK blat %.1f x %.1f x %.1f mm, %.1f cm3 | ucho %.1f x %.1f x %.1f, %.1f cm3, scianka %.1f | rowkow %d co %.0f mm | swiatlo %.1f | nad blatem %.1f | pret %.0f-%.0f mm | oczek na blat %d" % (
    bl.XLength, bl.YLength, bl.ZLength, blat_l.Volume / 1000.0, bu.XLength, bu.YLength, bu.ZLength, ucho_l.Volume / 1000.0, SCIANKA,
    2 * ROWKOW_NA_BLAT + 1, PODZIALKA, 2 * W, WYS - BLAT, PRET_MIN, PRET_MAX, n_hex))
