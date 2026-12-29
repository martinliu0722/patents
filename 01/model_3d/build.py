"""Shunt and cold plate. Units mm. Python 3.12, numpy, cadquery-ocp-novtk 7.9.3.1.1."""
from OCP.gp import gp_Pnt as P, gp_Vec, gp_Ax2, gp_Dir
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox,BRepPrimAPI_MakeCylinder,BRepPrimAPI_MakePrism,BRepPrimAPI_MakeTorus
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeFace,BRepBuilderAPI_MakePolygon
from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut,BRepAlgoAPI_Fuse
from OCP.BRepFilletAPI import BRepFilletAPI_MakeFillet
from OCP.BRepAdaptor import BRepAdaptor_Curve
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_EDGE,TopAbs_FACE,TopAbs_SOLID,TopAbs_REVERSED
from OCP.TopoDS import TopoDS,TopoDS_Compound
from OCP.BRep import BRep_Builder,BRep_Tool
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.TopLoc import TopLoc_Location
from OCP.XCAFDoc import XCAFDoc_DocumentTool,XCAFDoc_ColorGen
from OCP.TDocStd import TDocStd_Document
from OCP.TDataStd import TDataStd_Name
from OCP.TCollection import TCollection_ExtendedString as Str
from OCP.Quantity import Quantity_Color,Quantity_TOC_sRGB
from OCP.STEPCAFControl import STEPCAFControl_Writer
from OCP.STEPControl import STEPControl_AsIs,STEPControl_Reader
from OCP.IFSelect import IFSelect_RetDone
import math,json,struct,numpy as np
from pathlib import Path
out=Path('output');out.mkdir(exist_ok=True)
parts=[]
def allof(s,t):
    e=TopExp_Explorer(s,t)
    while e.More():
        yield e.Current()
        e.Next()
def compound(shapes):
    b=BRep_Builder();s=TopoDS_Compound();b.MakeCompound(s)
    for i in shapes:b.Add(s,i)
    return s
def box(x,y,z,w,d,h,r=0):
    s=BRepPrimAPI_MakeBox(P(x-w/2,y-d/2,z),w,d,h).Shape()
    if r:
        f=BRepFilletAPI_MakeFillet(s)
        for edge in allof(s,TopAbs_EDGE):
            e=TopoDS.Edge_s(edge); c=BRepAdaptor_Curve(e)
            if abs(c.Value(c.FirstParameter()).Z()-c.Value(c.LastParameter()).Z())>.001:f.Add(r,e)
        s=f.Shape()
    return s
def cylinder(x,y,z,r,h,dir=(0,0,1)):
    return BRepPrimAPI_MakeCylinder(gp_Ax2(P(x,y,z),gp_Dir(*dir)),r,h).Shape()
def prism(pts,vec):
    p=BRepBuilderAPI_MakePolygon()
    for v in pts:p.Add(P(*v))
    p.Close()
    return BRepPrimAPI_MakePrism(BRepBuilderAPI_MakeFace(p.Wire()).Face(),gp_Vec(*vec)).Shape()
def poly(x,y,z,r,h,axis=0):
    a=[(r*math.cos(i*math.pi/3),r*math.sin(i*math.pi/3)) for i in range(6)]
    if axis:return prism([(x,y+u,z+v) for u,v in a],(axis*h,0,0))
    return prism([(x+u,y+v,z) for u,v in a],(0,0,h))
def cut(s,*tools):return BRepAlgoAPI_Cut(s,tools[0] if len(tools)==1 else compound(tools)).Shape()
def fuse(a,b):return BRepAlgoAPI_Fuse(a,b).Shape()
def part(g,name,col,s,metal=.12):
    if isinstance(s,list):s=compound(s)
    assert BRepCheck_Analyzer(s).IsValid(),name
    parts.append((g,name,col,s,metal))
ends=(-1,1); groups=(-5,0,5)
mounts=[(i*35,j*22.9) for i in ends for j in ends]
def plate(z,h):
    return cut(box(0,0,z,84,52,h,3),*[cylinder(x,y,z-1,1.6,h+2) for x,y in mounts])
m=plate(0,8)
for i in ends:
    m=cut(m,box(i*4,i*19,4,24,3.6,5,.6))
    m=cut(m,cylinder(13*i,19*i,5.75,1.35,31,(i,0,0)))
def taper(x,y1,y2,w1,w2):
    return prism([(x-w1/2,y1,7),(x+w1/2,y1,7),(x+w2/2,y2,7),(x-w2/2,y2,7)],(0,0,2))
grooves=[]
for x in groups:
    grooves.append(taper(x,-13.7 if x else -17.6,12.6,.90,.60))
    for i in ends:grooves.append(taper(x+1.4*i,-12.6,17.6,.50,.80))
m=cut(m,*grooves)
# From below, the removable plug retains a disc on an annular shoulder.
for i in ends:
    x=5*i;y=-15.35
    for item in [cylinder(x,y,-.5,1.95,1.25),cylinder(x,y,0,1.42,4.2),cylinder(x,y,4,.55,2.3),
                 cylinder(x,y,5.85,.44,2.25,(0,1,0)),cylinder(x,-13.35,5.6,.39,2),
                 cylinder(x,y,3.6,.37,3,(0,-1,0))]:
        m=cut(m,item)
    # drill a short rising passage into inlet header
    m=cut(m,cylinder(x,-18.15,3.38,.39,1.1))
    part('reg',f'52 Orifice {i:+}','E6A43A',cut(cylinder(x,y,3.92,1.41,.28),cylinder(x,y,3.8,.235 if i==1 else .26,.6)),.55)
    part('reg',f'54 Seat ring {i:+}','B79E63',cut(cut(cylinder(x,y,3.1,1.36,.82),cylinder(x,y,3,.86,1)),cylinder(x,y,3.6,.37,2,(0,-1,0))))
    plug=fuse(cylinder(x,y,.05,1.91,.7),cylinder(x,y,.75,1.37,2.35))
    plug=cut(plug,poly(x,y,-.1,.94,.75),cylinder(x,y,2.7,1,1))
    plug=cut(plug,BRepPrimAPI_MakeTorus(gp_Ax2(P(x,y,1.62),gp_Dir(0,0,1)),1.37,.28).Shape())
    part('plug',f'53 Access plug {i:+}','798B9A',plug,.55)
    part('plug',f'55 Seal {i:+}','192D39',BRepPrimAPI_MakeTorus(gp_Ax2(P(x,y,1.62),gp_Dir(0,0,1)),1.26,.15).Shape())
part('base','33 Manifold 331-334','819BAD',m,.43)
for i in ends:
    y=i*19;z=5.75;side='IN' if i<0 else 'OUT'
    def tube(a,b,r):
        return cut(cylinder(a*i,y,z,r,b-a,(i,0,0)),cylinder((a-.2)*i,y,z,1.35,b-a+.4,(i,0,0)))
    nut=cut(poly(i*42,y,z,3.82,4.1,i),cylinder(i*41.9,y,z,1.35,5,(i,0,0)))
    part('base',side+' Fitting','AEC1CD',[nut,tube(46.1,48,2.7),tube(49.5,56,2.52),tube(56,57.2,2.97)],.64)
    part('base',side+' Collar','148DDD' if i<0 else 'DB4935',[tube(48,49.5,3.04),tube(57.2,57.9,2.95)])
jets=[box(x+a,0,7.8,.4 if a else .3,24,1.5) for x in groups for a in (-1.4,0,1.4)]
part('jet','32 Jet plate 321-322','61ACB6',cut(plate(8,1),*jets),.36)
slots=[box(x,(j-14.5)*.8,8.9,3.4,.4,.85) for x in groups for j in range(30)]
part('sink','31 Microchannel base 311','B3C5D3',cut(plate(9,3),*slots),.48)
part('pad','43 Insulating film','4A8AA4',box(0,0,12,84,36,.23,.6))
part('pad','41 AlN','F3E5C4',box(0,0,12.23,14,36,.77))
for i in ends:
    part('pad',f'42 Compliant pad {i:+}','A4D9D9',box(24.5*i,0,12.23,35,36,.77))
    lug=cut(box(i*31,0,13,54,36,4.5),cylinder(i*50,0,12,4.6,7))
    # round only the two exposed end corners
    f=BRepFilletAPI_MakeFillet(lug)
    for edge in allof(lug,TopAbs_EDGE):
        e=TopoDS.Edge_s(edge);c=BRepAdaptor_Curve(e);p=c.Value(c.FirstParameter());q=c.Value(c.LastParameter())
        if abs(p.X())>57 and abs(p.Z()-q.Z())>4:f.Add(5,e)
    part('shunt',('12' if i<0 else '13')+' Cu terminal','DA8349',f.Shape(),.57)
part('shunt','11 Alloy strip','646576',box(0,0,13,8,36,4.5),.53)
part('film','24 Adhesive insulation with windows 25','F8CB68',cut(box(0,0,17.5,70,30,.35,1.5),*[box(i*6,0,17,2.55,3.4,1.5,.28) for i in ends]))
part('film','21 Kelvin contacts','B86D22',[box(6*i,0,17.5,1.42,2.1,.35,.16) for i in ends],.48)
part('pcb','20 Sampling PCB','086556',box(0,0,17.85,70,30,1.35,1.5))
# Dry flange to chip: the long leg stays outside the copper envelope.
bridge=[(19.5,12),(25,12),(25,24),(7.5,24),(7.5,21.8),(21.5,21.8),(21.5,14),(19.5,14)]
part('arm','60 Edge bridge','EEA934',prism([(8,y,z) for y,z in bridge],(8,0,0)),.28)
part('arm','61 Chip insulator','FFE3A8',box(12,10.6,21.2,6,5,.6,.3))
part('pcb','22 Hot IC','253342',box(12,10.6,19.2,6.4,5.6,2,.3))
part('pcb','23 Compensation IC','233745',box(12,-10.6,19.2,4,3.4,1.32,.16))
# clamp lips rest only on bare copper margins
brackets=[];sleeves=[];bolts=[]
for x,y in mounts:
    i=1 if y>0 else -1
    contour=[(15.85,17.5),(18.65,17.5),(18.65,12),(25.7,12),(25.7,19.65),(15.85,19.65)]
    frame=prism([(x-4.5,v*i,z) for v,z in contour],(9,0,0))
    brackets.append(cut(frame,cylinder(x,y,11,2.1,10)))
    sleeves.append(cut(cylinder(x,y,12,2.05,7.65),cylinder(x,y,11,1.54,10)))
    bolts.append(fuse(cylinder(x,y,.2,1.4,19.45),cut(cylinder(x,y,19.65,2.55,1.96),poly(x,y,20.28,1.37,2))))
part('fix','72 Insulating clips','364A60',brackets)
part('fix','71 Limit sleeves','DACFAD',sleeves)
part('fix','70 Socket screws','B2C1C9',bolts,.67)

silk=[];pads=[];caps=[];leads=[];ics=[];tracks=[]
def chip(x,y,w,d,n,existing=False):
    if not existing:
        ics.append(box(x,y,19.34,w,d,1.28,.18))
        silk.append(cylinder(x-w/2+.7,y-d/2+.7,20.62,.22,.022))
    for i in ends:
        for k in range(n):
            v=y+(k-(n-1)/2)*(d-.8)/(n-1)
            leads.append(box(x+i*(w/2+.43),v,19.2,.86,.29,.48))
for entry in [(-17,5,9,9,11),(-4,-6.8,7.8,6,8),(24,2,5.6,10,10),(12,10.6,6.4,5.6,6,True),(12,-10.6,4,3.4,4,True)]:
    chip(*entry)
for x,y,n in [(-21,-11,7),(-18,-6,5),(-21,12,4),(-8,9,5),(2,4,6),(21,-10,5),(21,11,5)]:
    for k in range(n):
        a=x+k*2.1
        caps.append(box(a,y,19.2,1.05,1.45,.86))
        for j in ends:leads.append(box(a,y+j*.96,19.2,1.09,.47,.9))
for i in range(8):
    pads.append(cylinder(32,-9.1+2.6*i,19.2,.81,.06))
    if i: tracks.append(box(30.45,-9.1+2.6*i,19.2,1.46,.18,.025))
for x,y in [(-31,12),(-31,-12),(-6,0),(6,0),(17,-6),(17,6),(3,11),(-7,-11)]:
    pads.append(cylinder(x,y,19.2,.69,.07))
for i in range(7):
    tracks.append(box(-6,1.7+i*.78,19.2,8,.17,.035))
    tracks.append(box(10.5,-4.1+i*.78,19.2,6,.17,.035))
for i in ends:
    silk.append(box(0,i*14.3,19.2,66,.14,.04))
    silk.append(box(34*i,0,19.2,.14,26,.04))
part('pcb','IC packages','202E39',ics)
part('pcb','SMD passives','BE945C',caps)
part('pcb','Pins','B9C7C6',leads,.56)
part('pcb','Gold lands','E9B357',pads,.48)
part('pcb','Traces','33967C',tracks)
part('pcb','Silkscreen','EAF0DF',silk)
part('pcb','Connector','EEE7D0',cut(box(-29,0,19.2,7,16,5.4,.6),box(-29,0,20.42,5.4,14.4,5,.25)))
part('pcb','Connector pins','E2AB4F',[box(-29+i*1.15,2*j,20.42,.56,.56,3.55) for i in ends for j in range(-3,4)],.54)
def rgb(col):return [v/255 for v in bytes.fromhex(col)]
def name(lab,label):TDataStd_Name.Set_s(lab,Str(label))
def step():
    doc=TDocStd_Document(Str('BinXCAF'))
    st=XCAFDoc_DocumentTool.ShapeTool_s(doc.Main());ct=XCAFDoc_DocumentTool.ColorTool_s(doc.Main())
    root=st.NewShape();name(root,'Shunt Cooling Assembly')
    folders={}
    for g,label,col,s,metal in parts:
        if g not in folders:
            folders[g]=st.NewShape();name(folders[g],g.upper())
            name(st.AddComponent(root,folders[g],TopLoc_Location()),g.upper())
        k=st.AddShape(s,False);name(k,label)
        ct.SetColor(k,Quantity_Color(*rgb(col),Quantity_TOC_sRGB),XCAFDoc_ColorGen)
        name(st.AddComponent(folders[g],k,TopLoc_Location()),label)
    st.UpdateAssemblies()
    writer=STEPCAFControl_Writer()
    assert writer.Transfer(doc,STEPControl_AsIs)
    path=str(out/'ShuntCooling.step')
    assert writer.Write(path)==IFSelect_RetDone
    rd=STEPControl_Reader();assert rd.ReadFile(path)==IFSelect_RetDone;rd.TransferRoots()
    model=rd.OneShape()
    count=lambda s:sum(1 for _ in allof(s,TopAbs_SOLID))
    print('STEP',count(model),'solids',len(parts),'parts',len(folders),'groups',flush=True)
    assert count(model)==sum(count(s) for _,_,_,s,_ in parts)
    assert BRepCheck_Analyzer(model).IsValid()
def mesh(s):
    BRepMesh_IncrementalMesh(s,.035,False,.19,True)
    vertex=[];index=[]
    for face in allof(s,TopAbs_FACE):
        face=TopoDS.Face_s(face);loc=TopLoc_Location();tri=BRep_Tool.Triangulation_s(face,loc)
        offset=len(vertex)-1
        tr=loc.Transformation()
        for k in range(1,tri.NbNodes()+1):vertex.append(tri.Node(k).Transformed(tr).Coord())
        for k in range(1,tri.NbTriangles()+1):
            a,b,c=tri.Triangle(k).Get()
            if face.Orientation()==TopAbs_REVERSED:b,c=c,b
            index.append([offset+a,offset+b,offset+c])
    v=np.array(vertex);i=np.array(index)
    normals=np.zeros_like(v)
    a,b,c=v[i].transpose((1,0,2))
    n=np.cross(b-a,c-a)
    for k in range(3):np.add.at(normals,i[:,k],n)
    normals/=np.maximum(np.linalg.norm(normals,axis=1)[:,None],1e-12)
    return v,i,normals
def render():
    scene={'asset':{'version':'2.0','generator':'Shunt assembly / OCCT'},'scene':0,'scenes':[{'nodes':[]}],'nodes':[],'meshes':[],'materials':[],'bufferViews':[],'accessors':[]}
    data=bytearray();groups={};items=[]
    def acc(a,vector=True):
        a=np.ascontiguousarray(a,dtype='<f4' if vector else '<u4')
        view=len(scene['bufferViews'])
        scene['bufferViews'].append({'buffer':0,'byteOffset':len(data),'byteLength':a.nbytes,'target':34962 if vector else 34963})
        data.extend(a.tobytes())
        ac={'bufferView':view,'componentType':5126 if vector else 5125,'count':len(a),'type':'VEC3' if vector else 'SCALAR'}
        if vector:ac.update(min=a.min(0).tolist(),max=a.max(0).tolist())
        scene['accessors'].append(ac)
        return view
    def up(v):return v[:,[0,2,1]]*np.array([1,1,-1])
    for g,label,col,s,metal in parts:
        v,i,n=mesh(s)
        items.append(dict(g=g,name=label,color='#'+col,metal=metal,v=v.round(5).ravel().tolist(),i=i.ravel().tolist()))
        if g not in groups:
            groups[g]=len(scene['nodes']);scene['scenes'][0]['nodes'].append(groups[g])
            scene['nodes'].append({'name':g.upper(),'children':[]})
        scene['nodes'][groups[g]]['children'].append(len(scene['nodes']))
        j=len(scene['meshes'])
        scene['nodes'].append({'mesh':j,'name':label})
        scene['meshes'].append({'name':label,'primitives':[{'attributes':{'POSITION':acc(up(v)*.001),'NORMAL':acc(up(n))},'indices':acc(i.ravel(),False),'material':j}]})
        scene['materials'].append({'name':label,'pbrMetallicRoughness':{'baseColorFactor':[c**2.2 for c in rgb(col)]+[1],'metallicFactor':metal*.66,'roughnessFactor':.45}})
    scene['buffers']=[{'byteLength':len(data)}]
    info=json.dumps(scene,separators=(',',':')).encode()
    info+=b' '*(-len(info)%4)
    (out/'ShuntCooling.glb').write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(info)+len(data),len(info),b'JSON')+info+struct.pack('<I4s',len(data),b'BIN\0')+data)
    Path('work/data.json').write_text(json.dumps(items,separators=(',',':')),encoding='utf8')
if __name__=='__main__':
    step();render()








