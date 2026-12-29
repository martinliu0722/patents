from build import *
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
p=Path('work/data.json')
items=json.loads(p.read_text('utf8'))
half=box(11.7,0,-1,.6,80,32)
sect=[]
for g,label,col,s,metal in parts:
    if g=='fix':continue
    op=BRepAlgoAPI_Common(s,half)
    assert op.IsDone()
    sec=op.Shape()
    if not any(True for _ in allof(sec,TopAbs_SOLID)):continue
    v,i,n=mesh(sec)
    sect.append(dict(g=g,name=label,color='#'+col,metal=metal,section=True,v=v.round(5).ravel().tolist(),i=i.ravel().tolist()))
Path('work/section.json').write_text(json.dumps(sect,separators=(',',':')),encoding='utf8')
print('B-B',len(sect))

