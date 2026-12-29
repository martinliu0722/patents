from build import *
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
section=box(0,.40,-1,38,.20,32)
sect=[]
for g,label,col,s,metal in parts:
    if g not in ('base','jet','sink','pad','shunt','pcb','film'):continue
    op=BRepAlgoAPI_Common(s,section);assert op.IsDone()
    sec=op.Shape()
    if not any(True for _ in allof(sec,TopAbs_SOLID)):continue
    v,i,n=mesh(sec)
    sect.append(dict(g=g,name=label,color='#'+col,metal=metal,longitudinal=True,v=v.round(5).ravel().tolist(),i=i.ravel().tolist()))
Path('work/longsection.json').write_text(json.dumps(sect,separators=(',',':')),encoding='utf8')
print('A-A',len(sect))
