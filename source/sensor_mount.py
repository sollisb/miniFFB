"""Prototype: run with CadQuery installed. Dimensions in mm."""
from pathlib import Path
import cadquery as cq

ROOT = Path(__file__).resolve().parents[1]
# X lateral, Y fore/aft (positive away from motor), Z up.
def block(w,d,h,x,y,z):
    return cq.Workplane("XY").box(w,d,h).translate((x,y,z))
def slot_z(x,z,travel,diam):
    return cq.Workplane("XZ").center(x,z).slot2D(travel+diam,diam,90).extrude(30,both=True)
base = block(50,40,5,0,20,2.5)
upright = block(50,5,45,0,2.5,27.5).cut(block(28,15,34,0,2.5,28))
pedestal = base.union(upright)
for x in (-20,20):
    pedestal = pedestal.cut(slot_z(x,28.803,10,4.5))
    pedestal = pedestal.cut(cq.Workplane("XY").center(x,22).slot2D(24.5,4.5,90).extrude(10))
    gusset = cq.Workplane("YZ",origin=(x-2.5,0,0)).polyline([(5,5),(35,5),(5,35)]).close().extrude(5)
    # Gusset must not obstruct adjustment slots; use outer edge instead.
    # Omitted in this prototype pending clearance review.

# Carrier local origin at sensor centre. PCB slides down along Z.
# PCB thickness along Y; front is negative Y.
carrier = block(50,5,30,0,-2.5,0).cut(block(18.3,12,25,0,-2.5,2.5))
# Rear opening between the rails; front lips added separately.
carrier = carrier.cut(block(23.3,2.3,24,0,-3.85,0.5))
for sign in (-1,1):
    x=sign*(11.65-1.25)
    carrier=carrier.union(block(2.5,2,24,x,-6,0.5))
# Bottom stop at PCB lower edge; open top.
carrier=carrier.union(block(23.3,4.3,3,0,-3.85,-13))
for x in (-20,20):
    carrier=carrier.cut(cq.Workplane("XZ").center(x,0).circle(2.25).extrude(20,both=True))

def export(name,part):
    for folder,ext in (("cad/sensor_mount","step"),("stl/sensor_mount","stl")):
        path=ROOT/folder
        path.mkdir(parents=True,exist_ok=True)
        cq.exporters.export(part,str(path/f"{name}.{ext}"))
if __name__=="__main__":
    export("pedestal_prototype",pedestal)
    export("carrier_prototype",carrier)
