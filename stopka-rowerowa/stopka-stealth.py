"""Koncowka stopki rowerowej na rurke 14 mm - wersja "stealth" (plaskie, trojkatne fasety).

Uruchom:  /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd stopka-stealth.py
Wynik:    stopka-stealth-<wariant>.stl + .step w tym samym katalogu.

Uklad: podeszwa lezy na plaszczyznie XY (z=0) - tak tez sie drukuje.
Rurka wchodzi od gory, pochylona o KAT_POCHYLENIA w strone +X.
Bryla to pierscienie N-katow laczone na przemian obroconymi trojkatami (antypryzmat).
"""
import math
import os

import FreeCAD as App
import Part
import MeshPart

V = App.Vector

# ---- parametry (mm) -------------------------------------------------------
SREDNICA_RURKI = 14.0
KAT_POCHYLENIA = 20.0      # pochylenie rurki od pionu, gdy podeszwa lezy plasko
GLEBOKOSC_GNIAZDA = 26.0   # jak gleboko rurka wchodzi w nasadke
SCIANKA = 3.0              # minimalna grubosc scianki wokol rurki
DNO = 6.0                  # material pod koncem rurki (na osi)
N = 6                      # liczba bokow pierscieni (mniej = ostrzejszy wyglad)
PODESZWA_A = 22.0          # polos podeszwy wzdluz X (do wierzcholka)
PODESZWA_B = 16.5          # polos podeszwy wzdluz Y
PODESZWA_DX = -5.0         # przesuniecie srodka podeszwy
ROWKI = True               # rowki antyposlizgowe w podeszwie

WARIANTY = {
    "tpu": SREDNICA_RURKI - 0.2,    # elastyczny filament: ciasno, trzyma tarciem
    "petg": SREDNICA_RURKI + 0.2,   # sztywny filament: wcisk / odrobina kleju
}
# ---------------------------------------------------------------------------

OUT = os.path.dirname(os.path.abspath(__file__))
th = math.radians(KAT_POCHYLENIA)
AXIS = V(math.sin(th), 0, math.cos(th))
U = V(math.cos(th), 0, -math.sin(th))   # kierunek prostopadly do osi, w plaszczyznie XZ
W = V(0, 1, 0)
P0 = V(0, 0, DNO)                        # srodek dna gniazda
STEP = 2 * math.pi / N


def sole_ring(a, b, z):
    return [V(PODESZWA_DX + a * math.cos(i * STEP), b * math.sin(i * STEP), z) for i in range(N)]


def axis_ring(h, r, half):
    c = P0 + AXIS * h
    off = STEP / 2 if half else 0.0
    return [c + U * (r * math.cos(i * STEP + off)) + W * (r * math.sin(i * STEP + off)) for i in range(N)]


def tri(a, b, c):
    return Part.Face(Part.makePolygon([a, b, c, a]))


def band_aligned(lo, up):
    f = []
    for i in range(N):
        j = (i + 1) % N
        f += [tri(lo[i], lo[j], up[j]), tri(lo[i], up[j], up[i])]
    return f


def band_twist(lo, up, k):
    """up[i] lezy katowo miedzy lo[i+k] a lo[i+k+1] (k=0: gorny obrocony, k=-1: dolny obrocony)."""
    f = []
    for i in range(N):
        a, b = lo[(i + k) % N], lo[(i + k + 1) % N]
        f += [tri(a, b, up[i]), tri(up[i], b, up[(i + 1) % N])]
    return f


def cap(ring):
    return Part.Face(Part.makePolygon(ring + [ring[0]]))


def build(hole_d):
    r_hole = hole_d / 2.0
    # promien opisany tak, by najblizszy osi punkt faset (srodek krawedzi) dawal pelna scianke
    R = (SREDNICA_RURKI / 2.0 + 0.1 + SCIANKA) / math.cos(math.pi / N)
    top_c = P0 + AXIS * GLEBOKOSC_GNIAZDA

    r0 = sole_ring(PODESZWA_A - 1.2, PODESZWA_B - 1.2, 0.0)   # faza przy stole
    r1 = sole_ring(PODESZWA_A, PODESZWA_B, 2.4)
    r2 = axis_ring(8.0, R + 2.6, True)
    r3 = axis_ring(16.0, R, False)
    r4 = axis_ring(GLEBOKOSC_GNIAZDA, R, True)

    faces = [cap(r0)] + band_aligned(r0, r1) + band_twist(r1, r2, 0) \
        + band_twist(r2, r3, -1) + band_twist(r3, r4, 0) + [cap(r4)]
    shell = Part.Shell(faces)
    body = Part.Solid(shell)
    if body.Volume < 0:
        body.reverse()
    assert body.isValid() and shell.isClosed(), "powloka niezamknieta"

    # kontrola grubosci scianki: odleglosc powierzchni gniazda od powloki zewnetrznej
    wall = 99.0
    for h in [0.0, 2, 4, 6, 8, 10, 13, 16, 19, 22, 25, GLEBOKOSC_GNIAZDA - 0.2]:
        for a in range(0, 360, 15):
            ar = math.radians(a)
            p = P0 + AXIS * h + U * (r_hole * math.cos(ar)) + W * (r_hole * math.sin(ar))
            assert body.isInside(p, 1e-6, True), "gniazdo wychodzi poza bryle (h=%s, kat=%s)" % (h, a)
            faces_wo_top = shell.Faces[:-1]   # bez gornej plaszczyzny wlotu
            wall = min(wall, min(f.distToShape(Part.Vertex(p))[0] for f in faces_wo_top))

    hole = Part.makeCylinder(r_hole, GLEBOKOSC_GNIAZDA + 5.0, P0, AXIS)
    lead = Part.makeCone(r_hole, r_hole + 0.8, 1.2, top_c - AXIS * 1.2, AXIS)
    body = body.cut(hole).cut(lead)

    if ROWKI:
        x = PODESZWA_DX - PODESZWA_A + 5.0
        while x < PODESZWA_DX + PODESZWA_A - 5.0:
            g = Part.makeBox(1.6, 2 * PODESZWA_B + 4, 0.8, V(x, -PODESZWA_B - 2, -0.001))
            body = body.cut(g)
            x += 4.5

    body = body.removeSplitter()
    assert body.isValid(), "bryla niepoprawna"
    assert len(body.Solids) == 1, "oczekiwano jednej bryly"
    return body, wall


for name, d in WARIANTY.items():
    shape, wall = build(d)
    base = os.path.join(OUT, "stopka-stealth-%s" % name)
    shape.exportStep(base + ".step")
    mesh = MeshPart.meshFromShape(Shape=shape, LinearDeflection=0.03, AngularDeflection=0.12)
    mesh.write(base + ".stl")
    bb = shape.BoundBox
    print("WYNIK %s: otwor %.1f mm | gabaryt %.1f x %.1f x %.1f mm | objetosc %.1f cm3 | min. scianka %.2f mm | trojkatow %d" % (
        name, d, bb.XLength, bb.YLength, bb.ZLength, shape.Volume / 1000.0, wall, mesh.CountFacets))
