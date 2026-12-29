from build import *
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps
seen=[]
for g,name,col,s,_ in parts:
    for a in allof(s,TopAbs_SOLID):
        bound=Bnd_Box();BRepBndLib.AddOptimal_s(a,bound,False,False)
        aa=bound.Get()
        for b,bb,other in seen:
            if any(min(aa[k+3],bb[k+3])-max(aa[k],bb[k])<1e-6 for k in range(3)):continue
            common=BRepAlgoAPI_Common(a,b).Shape()
            prop=GProp_GProps(); BRepGProp.VolumeProperties_s(common,prop)
            if prop.Mass()>1e-7:print('Overlap',name,other,round(prop.Mass(),6),aa[:3])
        seen.append((a,aa,name))
print('Checked',len(seen))
