"""Test a small continuous open bore along every branch. Includes jet plate and slots."""
from build import *
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps
cold=compound([s for g,_,_,s,_ in parts if g in ('base','jet','reg','plug','sink')])
def path(*ps):
    for a,b in zip(ps,ps[1:]):
        v=gp_Vec(P(*a),P(*b))
        yield cylinder(*a,.042,v.Magnitude(),v.Coord())
def test(name,items):
    for k,bore in enumerate(items):
        prop=GProp_GProps()
        for solid in bodies:
            common=BRepAlgoAPI_Common(solid,bore)
            assert common.IsDone()
            BRepGProp.VolumeProperties_s(common.Shape(),prop)
            assert prop.Mass()<1e-8,(name,k,prop.Mass())
    print(name,'clear',flush=True)
bodies=[s for g,_,_,s,_ in parts if g in ('base','reg','plug')]
test('Ports',[*path((-59,-19,5.75),(-14,-19,5.75),(-14,-19,6.5),(6,-19,6.5)),*path((-7,19,6.5),(14,19,6.5),(14,19,5.75),(59,19,5.75))])
for x in groups:
    if x:
        test('Metered supply '+str(x),path((x,-19,6.5),(x,-18.15,6.5),(x,-18.15,3.6),(x,-15.35,3.6),(x,-15.35,5.85),(x,-13.35,5.85),(x,-13.35,7.5),(x,12,7.5)))
    else:test('Center feed',path((0,-19,6.5),(0,-19,7.5),(0,12,7.5)))
    for i in ends:
        t=x+1.4*i
        test('Return '+str(t),path((t,-12,7.5),(t,19,7.5),(t,19,6.5)))
bodies=[s for g,_,_,s,_ in parts if g=='jet']
for x in groups:
    for offset in (-1.4,0,1.4):
        test('Through plate '+str(x+offset),path((x+offset,0,7.5),(x+offset,0,9.35)))
from OCP.BRepClass3d import BRepClass3d_SolidClassifier
from OCP.TopAbs import TopAbs_OUT,TopAbs_IN
def classify(g):
    return BRepClass3d_SolidClassifier(next(s for group,_,_,s,_ in parts if group==g))
a=classify('base');b=classify('jet');c=classify('sink')
for x in groups:
    for j in range(30):
        y=(j-14.5)*.8
        for d in (-1.4,0,1.4):
            for tool,z in ((a,7.5),(b,8.5),(c,9.35)):
                tool.Perform(P(x+d,y,z),1e-6)
                assert tool.State()==TopAbs_OUT
        for d in (-.7,.7):
            c.Perform(P(x+d,y,9.35),1e-6);assert c.State()==TopAbs_OUT
        c.Perform(P(x,y,10),1e-6);assert c.State()==TopAbs_IN
print('90 grooves aligned, closed on dry side')
