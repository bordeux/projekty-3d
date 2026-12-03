"""Koncowka (nasadka) stopki rowerowej na rurke 14 mm.

Uruchom:  /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd stopka.py
Wynik:    stopka-<wariant>.stl + .step w tym samym katalogu.

Uklad: podeszwa lezy na plaszczyznie XY (z=0) - tak tez sie drukuje.
Rurka wchodzi od gory, pochylona o KAT_POCHYLENIA w strone +X.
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
SCIANKA = 3.2              # grubosc scianki przy wlocie
DNO = 6.0                  # material pod koncem rurki (na osi)
PODESZWA_A = 20.0          # polos podeszwy wzdluz X
PODESZWA_B = 14.5          # polos podeszwy wzdluz Y
PODESZWA_DX = -5.0         # przesuniecie srodka podeszwy (stopa "wystaje" przeciwnie do pochylenia)
ROWKI = True               # rowki antyposlizgowe w podeszwie

# wariant -> srednica otworu
WARIANTY = {
    "tpu": SREDNICA_RURKI - 0.2,    # elastyczny filament: ciasno, trzyma tarciem
    "petg": SREDNICA_RURKI + 0.2,   # sztywny filament: wcisk / odrobina kleju
}
# ---------------------------------------------------------------------------

OUT = os.path.dirname(os.path.abspath(__file__))
th = math.radians(KAT_POCHYLENIA)
AXIS = V(math.sin(th), 0, math.cos(th))
P0 = V(0, 0, DNO)  # srodek dna gniazda


def ellipse_wire(a, b, cx, z):
    e = Part.Ellipse(V(cx, 0, z), a, b)
    return Part.Wire([e.toShape()])


def circle_wire(center, r):
    # obrot wokol Y: lokalna os X okregu zostaje w plaszczyznie XZ,
    # dzieki czemu szwy przekrojow leza w jednej linii (loft sie nie skreca)
    c = Part.Circle(V(0, 0, 0), V(0, 0, 1), r)
    s = c.toShape()
    s.Placement = App.Placement(center, App.Rotation(V(0, 1, 0), KAT_POCHYLENIA))
    return Part.Wire([s])


def build(hole_d):
    r_hole = hole_d / 2.0
    r_top = SREDNICA_RURKI / 2.0 + SCIANKA
    top_c = P0 + AXIS * GLEBOKOSC_GNIAZDA

    sections = [
        ellipse_wire(PODESZWA_A - 1.0, PODESZWA_B - 1.0, PODESZWA_DX, 0.0),   # lekka faza przy stole
        ellipse_wire(PODESZWA_A, PODESZWA_B, PODESZWA_DX, 1.2),
        ellipse_wire(PODESZWA_A - 1.5, PODESZWA_B - 1.0, PODESZWA_DX + 0.8, 4.5),
        circle_wire(P0 + AXIS * 9.0, r_top + 1.6),
        circle_wire(P0 + AXIS * 15.0, r_top + 0.6),
        circle_wire(P0 + AXIS * 20.0, r_top),
    ]
    body = Part.makeLoft(sections, True, False)
    # prosta tuleja wokol rurki: gwarantuje pelna grubosc scianki az do wlotu
    # (sam gladki loft potrafi sie miedzy przekrojami "zapasc")
    sleeve = Part.makeCylinder(r_top, GLEBOKOSC_GNIAZDA - 3.0, P0 + AXIS * 3.0, AXIS)
    body = body.fuse(sleeve)

    # gniazdo na rurke (z zapasem ponad wlot) + faza ulatwiajaca wkladanie
    hole = Part.makeCylinder(r_hole, GLEBOKOSC_GNIAZDA + 5.0, P0, AXIS)
    lead = Part.makeCone(r_hole, r_hole + 0.8, 1.2, top_c - AXIS * 1.2, AXIS)
    body = body.cut(hole).cut(lead)

    if ROWKI:
        x = PODESZWA_DX - PODESZWA_A + 4.0
        while x < PODESZWA_DX + PODESZWA_A - 4.0:
            g = Part.makeBox(1.6, 2 * PODESZWA_B + 4, 0.8, V(x, -PODESZWA_B - 2, -0.001))
            body = body.cut(g)
            x += 4.5

    body = body.removeSplitter()
    assert body.isValid(), "bryla niepoprawna"
    assert len(body.Solids) == 1, "oczekiwano jednej bryly"
    return body


for name, d in WARIANTY.items():
    shape = build(d)
    base = os.path.join(OUT, "stopka-%s" % name)
    shape.exportStep(base + ".step")
    mesh = MeshPart.meshFromShape(Shape=shape, LinearDeflection=0.03, AngularDeflection=0.12)
    mesh.write(base + ".stl")
    bb = shape.BoundBox
    print("%s: otwor %.1f mm | gabaryt %.1f x %.1f x %.1f mm | objetosc %.1f cm3 | trojkatow %d" % (
        name, d, bb.XLength, bb.YLength, bb.ZLength, shape.Volume / 1000.0, mesh.CountFacets))

    # minimalna grubosc materialu miedzy gniazdem a podeszwa / sciana
    probe = Part.makeCylinder(d / 2.0, GLEBOKOSC_GNIAZDA, P0, AXIS)
    print("   najnizszy punkt gniazda nad stolem: %.2f mm" % probe.BoundBox.ZMin)
