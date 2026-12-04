from pathlib import Path
import cadquery as cq
ROOT=Path(__file__).resolve().parents[1]
H=28.802560569
# X lateral, Y away from motor, Z vertical
def b(w,d,h,x,y,z):
    return cq.Workplane('XY').box(w,d,h).translate((x,y,z))
ped=b(50,40,5,0,20,2.5).union(b(50,5,45,0,2.5,27.5)).cut(b(28,10,38,0,2.5,30))
for x in (-19,19):
    ped=ped.cut(cq.Workplane('XZ').center(x,H).slot2D(14.5,4.5,90).extrude(10,both=True))
    ped=ped.cut(cq.Workplane('XY').center(x,22).slot2D(24.5,4.5,90).extrude(6))
for x in (-25,22):
    ped=ped.union(cq.Workplane('YZ',origin=(x,0,0)).polyline([(5,5),(35,5),(5,40)]).close().extrude(3))
# carrier rear face Y=0, PCB groove from -4.3 to -2.0
car=b(46,2,27,0,-1,-1.5).cut(b(18.3,6,25,0,-1,0.5))
for s in (-1,1):
    car=car.union(b(3,4.3,24,s*13.15,-2.15,0))
    car=car.union(b(5.5,2,24,s*11.9,-5.3,0))
    car=car.union(b(8,5,16,s*19,-2.5,0))
    car=car.cut(cq.Workplane('XZ').center(s*19,0).circle(2.25).extrude(10,both=True))
car=car.union(b(29.3,6.3,3,0,-3.15,-13))
# through bolts and nuts, rather than inserts, for first prototype
if __name__=='__main__':
    for name,p in [('sensor_pedestal',ped),('sensor_carrier',car)]:
        assert p.val().isValid() and len(p.solids().vals())==1
        cq.exporters.export(p,str(ROOT/'cad/sensor_mount'/(name+'.step')))
        cq.exporters.export(p,str(ROOT/'stl/sensor_mount'/(name+'.stl')))
    a=cq.Assembly(); a.add(ped,name='pedestal'); a.add(car.translate((0,0,H)),name='carrier'); a.save(str(ROOT/'cad/assemblies/sensor_assembly.step'))
    assert ped.intersect(car.translate((0,0,H))).val().Volume()<1e-6
