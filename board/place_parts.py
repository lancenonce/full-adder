"""Starting placement for the full-adder board (run with KiCad's bundled Python).

Places every part, draws the 95 x 72 mm outline, adds silkscreen labels and a
GND pour on the bottom layer, and tidies reference labels. Traces are left to you.

    KPY=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3
    $KPY place_parts.py layouts/default/default.kicad_pcb

Close the board in the PCB Editor first (without saving), then reopen it after.

Note: KiCad 10 saves in a newer file format than atopile 0.15.9 reads (KiCad 9).
After running this with KiCad 10, `ato build` can no longer load the layout.
To change the circuit later: delete the .kicad_pcb, `ato build`, then re-run this.
"""
import sys, pcbnew
from pcbnew import VECTOR2I, FromMM as mm, EDA_ANGLE, DEGREES_T
path = sys.argv[1]
b = pcbnew.LoadBoard(path)
fps = {f.GetReference(): f for f in b.GetFootprints()}

X0, Y0, W, H = 100, 100, 95, 72          # board outline (mm)
place = {
    # power strip along the top
    "J1": (110, 109, 0),
    "D1": (126, 109, 180),   # VIN pad toward J1, VCC pad toward the chips
    "C2": (140, 109, 0),     # 10 uF bulk
    # logic chips, signal flows left -> right: XOR, AND, OR
    "U3": (122, 128, 0),     # 74HC86
    "U1": (147, 128, 0),     # 74HC08
    "U2": (172, 128, 0),     # 74HC32
    # 100 nF decoupling caps directly above pin 14 (VCC)
    "C4": (116, 120.5, 0),
    "C1": (141, 120.5, 0),
    "C3": (166, 120.5, 0),
    # inputs, bottom left
    "SW1": (111, 152, 180),  # A/B/CIN pins face up toward the chips
    "R2": (124, 151, 270), "R1": (128, 151, 270), "LED1": (126, 163, 0),   # A
    "R4": (135, 151, 270), "R3": (139, 151, 270), "LED2": (137, 163, 0),   # B
    "R6": (146, 151, 270), "R5": (150, 151, 270), "LED3": (148, 163, 0),   # CIN
    # outputs, bottom right
    "R8": (170, 151, 270), "LED5": (170, 163, 0),   # S
    "R7": (183, 151, 270), "LED4": (183, 163, 0),   # COUT
}
for ref, (x, y, rot) in place.items():
    f = fps[ref]
    f.SetOrientation(EDA_ANGLE(rot, DEGREES_T))
    f.SetPosition(VECTOR2I(mm(x), mm(y)))

# remove any old outline / labels this script made, then draw new ones
for d in list(b.GetDrawings()):
    if d.GetLayer() == pcbnew.Edge_Cuts or (isinstance(d, pcbnew.PCB_TEXT) and d.GetText().startswith(("A", "B", "CIN", "S", "COUT", "+5V", "GND", "FULL ADDER"))):
        b.Remove(d)
r = pcbnew.PCB_SHAPE(b); r.SetShape(pcbnew.SHAPE_T_RECT)
r.SetStart(VECTOR2I(mm(X0), mm(Y0))); r.SetEnd(VECTOR2I(mm(X0 + W), mm(Y0 + H)))
r.SetLayer(pcbnew.Edge_Cuts); r.SetWidth(mm(0.1)); b.Add(r)

def label(text, x, y, size=1.5):
    t = pcbnew.PCB_TEXT(b); t.SetText(text); t.SetLayer(pcbnew.F_SilkS)
    t.SetPosition(VECTOR2I(mm(x), mm(y)))
    t.SetTextSize(VECTOR2I(mm(size), mm(size))); t.SetTextThickness(mm(size * 0.15)); b.Add(t)
for txt, x, y in [("A", 126, 168), ("B", 137, 168), ("CIN", 148, 168), ("S", 170, 168), ("COUT", 183, 168),
                  ("+5V", 107.5, 103.5), ("GND", 112.5, 103.5)]:
    label(txt, x, y)
label("FULL ADDER", 178, 108, 2.0)
label("ON = 1", 111, 160, 1.2)

# GND copper pour on the bottom layer: every GND pad connects without routing
for z in list(b.Zones()):
    b.Remove(z)
gnd = b.FindNet("GND")
z = pcbnew.ZONE(b); z.SetLayer(pcbnew.B_Cu); z.SetNet(gnd)
z.SetLocalClearance(mm(0.4)); z.SetMinThickness(mm(0.25))
o = z.Outline(); o.NewOutline()
m = 0.5
for px, py in [(X0 + m, Y0 + m), (X0 + W - m, Y0 + m), (X0 + W - m, Y0 + H - m), (X0 + m, Y0 + H - m)]:
    o.Append(mm(px), mm(py))
b.Add(z)
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
for f in b.GetFootprints():
    ref = f.Reference()
    ref.SetTextAngle(EDA_ANGLE(0, DEGREES_T))   # always read left-to-right
    ref.SetTextSize(VECTOR2I(mm(1.0), mm(1.0))); ref.SetTextThickness(mm(0.15))
    bb = f.GetBoundingBox(False, False)          # body without text
    name = f.GetReference()
    if name.startswith("R"):                     # vertical resistors: label to the left of the body
        ref.SetPosition(VECTOR2I(bb.GetLeft() - mm(1.3), f.GetPosition().y))
        ref.SetTextAngle(EDA_ANGLE(90, DEGREES_T))
    elif name.startswith("LED"):                 # LEDs: label between resistor and LED
        ref.SetPosition(VECTOR2I(f.GetPosition().x, bb.GetTop() - mm(0.9)))
    else:                                        # everything else: just above the body
        ref.SetPosition(VECTOR2I(f.GetPosition().x, bb.GetTop() - mm(0.9)))
for r in ("R1", "R3", "R5"):                      # LED resistors: label on the right side
    f = fps[r]; bb = f.GetBoundingBox(False, False)
    f.Reference().SetPosition(VECTOR2I(bb.GetRight() + mm(1.3), f.GetPosition().y))
for r in ("J1", "SW1"):                           # label to the left, vertical
    f = fps[r]; bb = f.GetBoundingBox(False, False); t = f.Reference()
    t.SetPosition(VECTOR2I(bb.GetLeft() - mm(1.3), f.GetPosition().y)); t.SetTextAngle(EDA_ANGLE(90, DEGREES_T))
b.Save(path)
print("placed", len(place), "parts; outline", W, "x", H, "mm; GND pour on B.Cu")
