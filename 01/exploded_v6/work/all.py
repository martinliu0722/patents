from pathlib import Path
out=Path('output/DXF')
files=sorted(out.glob('Fig*.dxf'),key=lambda f:('Z' if f.stem=='Fig00' else f.stem))
assert len(files)==14
hdr=files[0].read_text('gbk').split('ENTITIES\n')[0]+'ENTITIES\n'
hdr=hdr.replace('10\n180\n20\n136','10\n570\n20\n720')
data=[]
def emit(*a):data.extend(str(i) for i in a)
def l(x,y,X,Y):emit(0,'LINE',8,'MARK',10,x,20,y,30,0,11,X,21,Y,31,0)
for j,file in enumerate(files):
 x=j%3*190+5;y=(4-j//3)*144+2
 for u,v,t,q in [(0,0,184,0),(184,0,184,140),(184,140,0,140),(0,140,0,0)]:l(x+u,y+v,x+t,y+q)
 raw=file.read_text('gbk')
 H=float(raw.split('$EXTMAX\n')[1].splitlines()[3])
 a=raw.split('ENTITIES\n')[1].split('0\nENDSEC')[0].splitlines()
 for k in range(0,len(a),2):
  code=int(a[k]);v=a[k+1]
  if code in [10,11]:v=round(float(v)+x+2,5)
  elif code in [20,21]:v=round(float(v)+y+70-H/2,5)
  emit(code,v)
def text(x,y,s,h):
 emit(0,'TEXT',8,'TEXT',10,x,20,y,30,0,40,h,1,s,7,'CN',72,1,73,2,11,x,21,y,31,0)
for x,y,u,v in [(385,2,569,2),(385,142,569,142),(385,2,385,142),(569,2,569,142),(390,100,564,100)]:l(x,y,u,v)
text(477,124,'分流器与采样电路板协同冷却装置',6)
text(477,110,'PCB 紧贴装配    /    技术交底书 V6.0',4.8)
text(477,86,'图1  整体爆炸图    图1-1  总装三视图',4.4)
text(477,71,'A-A    采样侧见图2-1，冷板侧见图5',4.4)
text(477,56,'B-B    装配见图2，绕边导热见图8',4.4)
text(477,41,'C-C    图4左支路的入口座见图7',4.4)
text(477,18,'机密    /    结构示意，尺寸以正文和标注为准',4)
count=sum(data[i]=='0' for i in range(0,len(data),2))
Path('work/Overview.count').write_text(str(count))
print(count)
(out/'Overview.dxf').write_bytes((hdr+'\n'.join(data)+'\n0\nENDSEC\n0\nEOF\n').replace('\n','\r\n').encode('gbk'))
