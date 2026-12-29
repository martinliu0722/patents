import sys, json, math
from pathlib import Path
sys.path.insert(0,str(Path('../model_3d').resolve()))
from build import *
from OCP.HLRAlgo import HLRAlgo_Projector
from OCP.HLRBRep import HLRBRep_Algo, HLRBRep_HLRToShape
from OCP.gp import gp_Trsf
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.BRepBndLib import BRepBndLib
from OCP.Bnd import Bnd_Box
from OCP.GeomAbs import GeomAbs_Line
from OCP.BRepLib import BRepLib
from OCP.GCPnts import GCPnts_QuasiUniformDeflection
z={'arm':110,'pcb':89,'film':78,'shunt':64,'pad':49,'sink':33,'jet':17,'base':0,'reg':-9,'plug':-14,'fix':82}
components=[]
for g,label,col,s,metal in parts:
 if label in ['Pins','SMD passives','Silkscreen','Traces','Gold lands','Connector pins'] or label.startswith('55 '):continue
 for a in allof(s,TopAbs_SOLID):
  b=Bnd_Box();BRepBndLib.AddOptimal_s(a,b,False,False)
  t=gp_Trsf();t.SetTranslation(gp_Vec(0,math.copysign(15,b.Get()[1]) if g=='fix' else 0,z[g]))
  components.append(BRepBuilderAPI_Transform(a,t,True).Shape())
az=.4;el=.25
p=gp_Ax2(P(0,0,0),gp_Dir(math.cos(el)*math.sin(az),-math.cos(el)*math.cos(az),math.sin(el)),gp_Dir(math.cos(az),math.sin(az),0))
algo=HLRBRep_Algo();algo.Add(compound(components));algo.Projector(HLRAlgo_Projector(p));algo.Update();algo.Hide()
view=HLRBRep_HLRToShape(algo)
edges=[]
for s in [view.VCompound(),view.OutLineVCompound()]:
 if s.IsNull(): continue
 BRepLib.BuildCurves3d_s(s)
 for v in allof(s,TopAbs_EDGE):
  e=TopoDS.Edge_s(v);c=BRepAdaptor_Curve(e)
  if c.GetType()==GeomAbs_Line: pts=[c.Value(c.FirstParameter()),c.Value(c.LastParameter())]
  else:
   r=GCPnts_QuasiUniformDeflection(c,.075)
   pts=[r.Value(k) for k in range(1,r.NbPoints()+1)]
  edges.append([[pt.X(),pt.Y()] for pt in pts])
print(len(edges));Path('work/lines.json').write_text(json.dumps(edges))

