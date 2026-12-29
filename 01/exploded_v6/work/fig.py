from PIL import Image,ImageFont,ImageDraw
import math, json
from pathlib import Path
from xml.sax.saxutils import escape
O=Path('output')
K=16
widths={'CUT':.55,'PART':.42,'DETAIL':.28,'HATCH':.17,'AXIS':.19,'FLOW':.38,'MARK':.24,'TEXT':.28}
def start(i,h=94):
 global N,H,img,g,ent
 N='Fig01-1d' if i==12 else 'Fig01-1' if i==1 else 'Fig02-1' if i==13 else 'Fig01d' if i==12 else 'Fig%02d'%i; H=h; ent=[]
 img=Image.new('L',(180*K,h*K),255);g=ImageDraw.Draw(img)
def L(x,y,u,v,k='PART'):
 if math.hypot(u-x,v-y)<.001:return
 g.line((x*K,y*K,u*K,v*K),0,round(K*widths[k]))
 ent.append((k,'LINE',x,y,u,v))
def P(*pts,k='PART'):
 for a,b in zip(pts,pts[1:]): L(*a,*b,k)
def R(x,y,w,h,k='PART'):
 P((x,y),(x+w,y),(x+w,y+h),(x,y+h),(x,y),k=k)
def C(x,y,r,k='PART'):
 g.ellipse(((x-r)*K,(y-r)*K,(x+r)*K,(y+r)*K),outline=0,width=round(K*widths[k]))
 ent.append((k,'CIRCLE',x,y,r))
def T(x,y,t,s=4.35):
 t=str(t)
 f=ImageFont.truetype('C:/Windows/Fonts/'+('simhei.ttf' if not t.isascii() else 'arial.ttf'),round(s*K))
 g.text((x*K,y*K),t,fill=0,font=f,anchor='mm')
 ent.append(('TEXT','TEXT',x,y,t,s))
def hashbox(x,y,w,h,step=3,rev=False):
 p=step
 while p<w+h-.01:
  a=max(0,p-h);b=min(w,p)
  L(x+(w-a if rev else a),y+p-a,x+(w-b if rev else b),y+p-b,'HATCH');p+=step
def B(x,y,w,h,step=3,rev=False):
 R(x,y,w,h);hashbox(x,y,w,h,step,rev)
def dash(x,y,u,v,step=3):
 z=math.hypot(u-x,v-y);n=max(1,round(z/step))
 for j in range(n):
  a=j/n;b=(j+.57)/n;L(x+(u-x)*a,y+(v-y)*a,x+(u-x)*b,y+(v-y)*b,'AXIS')
def head(x,y,u,v,k='FLOW',z=2):
 a=math.atan2(v-y,u-x)
 for s in [-.38,.38]:L(u,v,u-z*math.cos(a+s),v-z*math.sin(a+s),k)
def A(x,y,u,v,k='FLOW',z=2):
 L(x,y,u,v,k);head(x,y,u,v,k,z)
def lead(x,y,u,v,t):
 d=1 if u>x else -1
 P((x+4.3*d,y),(x+8*d,y),(u,v),k='MARK');T(x,y,t);C(u,v,.43,'MARK')
def dim(x,u,y,t,y0):
 for xx in [x,u]:L(xx,y0,xx,y+(1 if y>y0 else -1),'MARK')
 A((x+u)/2-1,y,x,y,'MARK',1.65);A((x+u)/2+1,y,u,y,'MARK',1.65)
 L((x+u)/2-1,y,(x+u)/2+1,y,'MARK')
 T((x+u)/2,y-2.8,t,3.9)
titles=[["现有技术附图    普通换热板","原理剖视示意","a、b 为分流器的铜端和合金带，c 为导热层，d 为换热板，e 为通道。"],["图1-1    PCB 紧贴式总装三视图","图1合拢后的第一角投影","A-A 采样侧见图2-1，冷板侧见图5。B-B 贴合关系见图2。"],["图1-1(d)    接触面与缝窗","沿用图1-1(c)的俯视方向","移去 PCB 和膜24，叠加射流板开口。A-A 穿过同一排短槽，局部剖视见图5。"],["图2    B-B 总装剖视图","剖切位置见图1-1(c)","板20经薄膜24贴合分流器10，图中膜厚放大。冷板30见图3，框 I 见图8。"],["图3    冷板轴测分解示意图","图1中冷板30的局部分解","31、32的开口对应关系见图6，33的流道见图4。31的槽口朝下，按透视示出。"],["图4    歧管本体俯视图","图3中零件33的槽面","入口座沿 C-C 剖开见图7。三组指形槽与板上开口的对应关系见图5、图6。"],["图5    A-A 局部放大剖视图","剖切位置见图1-1(c)、图1-1(d)","沿 +Y 观察。采样侧见图2-1，虚框 II 为右均温区，变形见图9(a)、(b)。"],["图6    零件俯视与对位投影","取自图3中零件32、31","同向对位，虚线为缝窗中心。框 III 中单条短槽的两种形状见图9(c)、(d)。"],["图7    C-C 入口座局部剖视图","剖切位置见图4左支路","左图沿供液方向剖开，右图为两种孔径的节流片52端面图。"],["图8    局部 I 的三种装配剖视图","取自图2右端，视向不变","三种构型均以膜24贴合板20和分流器10。上方导热垫61只接触器件22。"],["图9    局部 II、III 的结构变形","上排剖视，下排平面投影","(a)、(b) 对应图5右均温区，(c)、(d) 对应图6(b)单条短槽，均为示意放大。"],["图10    制冷系统原理图","制冷剂流向示意","冷板30的进、出口对应图4的 IN、OUT。80 与 83 分别控制两条并联支路。"]]
titles.append(['图1    协同冷却装置整体爆炸图','合拢后的三视图见图1-1','各层沿装配方向分开，紧固件向外移示。冷板三层（31、32、33）的开口关系见图3至图6。'])
def chain(x,y,X,Y):
 length=math.hypot(X-x,Y-y);u=(X-x)/length;v=(Y-y)/length
 for a in range(0,int(length)+1,10):
  for l,r in [(a,a+6),(a+7.7,a+8.3)]:
   if l>=length:continue
   r=min(r,length);L(x+l*u,y+l*v,x+r*u,y+r*v,'AXIS')
def detail(x,y,w,h,tag,cx,cy,ref):
 for a,b,c,d in [(x,y,x+w,y),(x+w,y,x+w,y+h),(x+w,y+h,x,y+h),(x,y+h,x,y)]:dash(a,b,c,d,2.4)
 if tag=='III':
  P((x+w,y+h/2),(176,y+h/2),(176,97),(173,97),k='MARK')
 else:P((cx,y+h),(cx,cy-3),k='MARK')
 T(cx,cy,tag+'  '+ref,3.9)
def finish():
 global ent,H,img,g
 j=0 if N in ['Fig00','Fig02-1'] else 1 if N=='Fig01-1' else 2 if N=='Fig01-1d' else 12 if N=='Fig01' else int(N[-2:])+1
 title,side,ref=('图2-1    PCB 贴合与取样详图','沿图1-1(c)的 A-A 剖开','上图沿厚度方向放大，下图移去 PCB。两处采样连接21分别穿过窗口25，膜24覆盖其余区域。') if N=='Fig02-1' else titles[j]
 offset=13
 H+=24
 img2=Image.new('L',(180*K,H*K),255);img2.paste(img,(0,offset*K));img=img2;g=ImageDraw.Draw(img)
 tmp=ent;ent=[]
 for k,typ,x,y,*vals in tmp:
  if typ=='LINE':vals[1]+=offset
  ent.append((k,typ,x,y+offset,*vals))
 T(3+sum(1 if ord(v)>127 else .5 for v in title)*2.45,5.3,title,4.9)
 T(177-sum(1 if ord(v)>127 else .5 for v in side)*1.95,5.5,side,3.9)
 L(2,10.5,178,10.5,'DETAIL');L(2,H-10,178,H-10,'AXIS')
 T(90,H-5,ref,3.65)
 svg=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 180 {H}" width="180mm" height="{H}mm"><rect width="180" height="{H}" fill="white"/>']
 d=[]
 def f(*a):d.extend(str(round(v,5)) if type(v)==float else str(v) for v in a)
 f(0,'SECTION',2,'HEADER',9,'$ACADVER',1,'AC1009',9,'$DWGCODEPAGE',3,'ANSI_936',9,'$EXTMIN',10,0,20,0,30,0,9,'$EXTMAX',10,180,20,H,30,0,0,'ENDSEC',0,'SECTION',2,'TABLES',0,'TABLE',2,'LTYPE',70,1,0,'LTYPE',2,'CONTINUOUS',70,0,3,'Solid',72,65,73,0,40,0,0,'ENDTAB',0,'TABLE',2,'LAYER',70,len(widths)+1)
 for k in ['0']+list(widths):f(0,'LAYER',2,k,70,0,62,7,6,'CONTINUOUS')
 f(0,'ENDTAB',0,'TABLE',2,'STYLE',70,2,0,'STYLE',2,'STANDARD',70,0,40,0,41,1,50,0,71,0,42,3,3,'arial.ttf',4,'',0,'STYLE',2,'CN',70,0,40,0,41,1,50,0,71,0,42,3,3,'simhei.ttf',4,'',0,'ENDTAB',0,'ENDSEC',0,'SECTION',2,'BLOCKS',0,'ENDSEC',0,'SECTION',2,'ENTITIES')
 for k,w in widths.items():
  svg.append(f'<g id="{k}" stroke="black" stroke-width="{w}" fill="none">')
  for kk,typ,x,y,*vals in ent:
   if kk!=k:continue
   f(0,typ,8,k,10,x,20,H-y,30,0)
   if typ=='LINE':
    u,v=vals;f(11,u,21,H-v,31,0)
    svg.append(f'<path d="M{x:.4f},{y:.4f} L{u:.4f},{v:.4f}"/>')
   if typ=='CIRCLE':
    r=vals[0];f(40,r);svg.append(f'<circle cx="{x}" cy="{y}" r="{r}"/>')
   if typ=='TEXT':
    t,s=vals;f(40,s*.71,1,t,7,('CN' if not t.isascii() else 'STANDARD'),72,1,73,2,11,x,21,H-y,31,0)
    svg.append(f'<text font-family="Arial,SimHei,sans-serif" font-size="{s}" text-anchor="middle" stroke="none" fill="black" x="{x}" y="{y+.34*s}">{escape(t)}</text>')
  svg.append('</g>')
 svg.append('</svg>');f(0,'ENDSEC',0,'EOF')
 (O/'SVG'/(N+'.svg')).write_text('\n'.join(svg),encoding='utf8')
 (O/'DXF'/(N+'.dxf')).write_text('\n'.join(d)+'\n',encoding='gbk')
 img.save('work/'+N+'.png')
 img.resize((828,round(4.6*H))).save('work/s'+N+'.png')
 print(N,len(ent))
 (Path('work')/(N+'.count')).write_text(str(len(ent)))
# prior art
start(0,54)
R(24,6,132,12);L(77,6,77,18);L(103,6,103,18)
T(48,12,'a');T(90,12,'b');T(132,12,'a')
B(24,18,132,4,3)
R(20,22,140,24);R(26,28,128,12)
for x in (45,82,120):A(x,34,x+12,34)
lead(9,13,25,20,'c');lead(171,19,158,26,'d');T(89,50,'e');L(89,47,89,39,'MARK')
finish()
# nominal area and layer location
start(1,114)
# front and right; common z levels
for x,w in [(8,48),(67,94)]:
 R(x,28,w,10)
 L(x,32,x+w,32,'DETAIL');L(x,33,x+w,33,'DETAIL')
for x,w in [(14,36),(72,84)]:
 R(x,21,w,6);R(x,27,w,1,'DETAIL')
for x,w in [(16,32),(79,70)]:
 R(x,17.5,w,2.65)
 B(x,20.15,w,.85,1.9,True)
for x in [110,118]:L(x,21,x,27)
# PCB seated against shunt
R(18,14.5,4,3)
R(41,13.5,5,4);R(123,13.5,6,4)
R(41,12.5,5,1);R(123,12.5,6,1)
P((40,12.5),(40,9.5),(59,9.5),(59,31),(56,31),(56,28),(56,12.5),(40,12.5))
R(122,9.5,8,3)
R(124,14.5,4,3)
for x in [122,130]:
 L(x,12.5,x,17.5,'DETAIL');dash(x,17.5,x,31,2.5)
dash(122,31,130,31)
lead(7,12,17,20.55,24)
T(32,3.4,'(b)  右视图',4)
T(114,3.4,'(a)  主视图',4)
for y in [28,38,17.5,21]:dash(60,y,66,y,2.4)
for x in [67,161,72,156]:dash(x,39,x,53,2.8)
# top view
R(67,54,94,48)
R(72,60,84,36)
R(79,62,70,32)
R(122,51,8,19)
R(124,88,4,4)
for x in [110,118]:
 L(x,60,x,62);L(x,94,x,96)
 dash(x,62,x,94,3)
for x,y,t in [(69.5,57,30),(75.4,85,10),(88,67,20)]:T(x,y,t,3.5)
for x,y,t in [(84,24,12),(114,24,11),(144,24,13),(98,36,30),(32,24,10),(32,36,30)]:T(x,y,t,3.7)
lead(80,10,89,18.8,20);lead(149,10,129,11,60)
# cutting indicators
for x in [63,165]:
 A(x,77.6,x,69,'CUT',2.5);T(x,65,'A',4.6)
for y in [47,106]:
 A(126,y,117.5,y,'CUT',2.5);T(113,y,'B',4.6)
chain(63,77.6,165,77.6)
chain(126,47,126,106)
for x in [63,165]:L(x,77.6,x+(5 if x==63 else -5),77.6,'CUT')
for y in [47,106]:L(126,y,126,y+(4 if y==47 else -4),'CUT')
lead(145,70,129,68,60)
T(86,109,'(c)  俯视图',4)
A(16,72,34,72);A(16,72,16,56);T(38,72,'X');T(16,52,'Y')
T(30,84,'A-A  见图2-1、图5',3.85)
T(30,93,'B-B    见图2',4.5)
T(30,104,'接触面投影见图1-1(d)',3.9)
finish()

start(12,91)
x0=90;sc=1.75
R(16.5,17,147,63)
for x in [83,97]:L(x,17,x,80)
for t,x in [(12,44),(11,90),(13,136)]:T(x,23,t)
dim(16.5,163.5,8,'84',16);dim(83,97,87,'8',81)
for y in [17,80]:L(164,y,173,y,'MARK')
A(171,44,171,17,'MARK');A(171,53,171,80,'MARK');T(171,48.5,'36',3.8)
for x in [81.25,90,98.75]:
 for j in [-1,0,1]:
  a=x+2.45*j;w=.7 if j else .525
  R(a-w/2,27.5,w,42,'DETAIL')
lead(60,13,83,18,14);lead(120,13,97,18,15)
lead(56,38,81.25,42,321);lead(123,56,101.2,52,322)
A(29,66,48,66);A(29,66,29,58);T(52,66,'X');T(29,54,'Y')
for x in [14,166]:
 T(x,35,'A');A(x,47.8,x,39,'CUT')
chain(14,47.8,166,47.8)
T(56,72,'电流',3.7);A(63,72,74,72)
finish()
# direct contact, section through Y
start(2,89)
R(26,33,111,10);T(79,38,'10   分流器')
B(26,43,111,3.5,3)
R(18,46.5,133,11)
B(18,57.5,133,3,3,True);R(18,60.5,133,13)
R(34,26,99,5.3);T(81,28.6,'20   采样 PCB',3.85)
B(34,31.3,99,1.7,2.3,True)
R(41,20,10,6);R(109,17,19,9);T(118.5,21.5,22)
B(109,14,19,3,2)
P((107,14),(107,9),(159,9),(159,54),(151,54),(151,48),(153,48),(153,14),(107,14))
B(13,30,19,3,2)
R(10,33,8,13.5);R(10,46.5,8,11)
R(8,27,12,3);R(8,57.5,12,4)
R(12.5,30,3,27.5,'DETAIL')
lead(28,12,46,20,23)
T(76,12,'24   绝缘贴合膜',4.5);P((76,15),(60,21),(60,32.1),k='MARK');C(60,32.1,.48,'MARK')
lead(94,4,110,15,61);lead(170,19,156,25,60)
lead(11,6,25,31,72);lead(6,20,14,28,70);lead(6,72,11,39,71)
lead(170,36,136,44.5,40)
for x,u,v,t in [(24,27,51,31),(62,61,59,32),(99,99,70,33)]:lead(x,82,u,v,t)
P((161,46.5),(162,46.5),(162,73.5),(161,73.5),k='MARK');T(167,60,30)
T(131,81,'Y');A(115,81,126,81);detail(103,5.5,57.5,51,'I',131,66,'图8')
finish()
start(13,108)
T(90,4,'(a)  A-A 采样侧剖视放大',4.25)
R(15,15,150,9);T(90,19.5,'20   采样 PCB',4.5)
for x,t in [(15,12),(54,11),(126,13)]:
 w=72 if x==54 else 39
 R(x,29,w,13);T(x+w/2,35.5,t)
for x,w in [(15,14),(43,94),(151,14)]:B(x,24,w,5,2.7,True)
for x in [36,144]:
 R(x-4,24,8,1.4)
 B(x-3,25.4,6,3.6,1.8)
 lead(x-13,9,x,27,21)
 lead(x+13,9,x+5,27,25)
lead(58,10,70,26,24)
lead(6,48,54,40,14);lead(174,48,126,40,15)
for x in [36,144]:dash(x,42,x,76,3.2)
T(90,52,'(b)  绝缘贴合膜开窗俯视图',4.25)
R(15,61,150,37)
for x in [54,126]:dash(x,61,x,98,4)
for x in [36,144]:
 R(x-7,72,14,13)
 R(x-3,75,6,7);hashbox(x-3,75,6,7,2)
 lead(x+10,102,x+6,84,25)
 lead(x-11,56,x-1,76,21)
for x in [11,169]:
 A(x,78.5,x,70,'CUT',2.5);T(x,66,'A')
chain(11,78.5,169,78.5)
T(90,69,'24   绝缘贴合膜',4)
T(90,89,'11   合金带投影',4)
T(90,104,'X',3.7);A(70,104,85,104)
finish()
# exploded stack isometric
start(3,111)
def xy(x,y,z):return (19+x+y*.64,z-y*.42)
def path2(pts,z,k='PART'):P(*(xy(x,y,z) for x,y in pts),k=k)
def face(x,y,w,h,z,k='DETAIL'):path2([(x,y),(x+w,y),(x+w,y+h),(x,y+h),(x,y)],z,k)
for z,h in [(27,6),(59,2),(93,10)]:
 face(0,0,108,42,z,'PART')
 path2([(0,0),(108,0),(108,42)],z+h)
 for x,y in [(0,0),(108,0),(108,42)]:
  L(*xy(x,y,z),*xy(x,y,z+h))
 if z!=93:
  for x,y in [(0,0),(108,0),(108,42)]:dash(*xy(x,y,z+h+.8),*xy(x,y,z+31))
for x in [32,54,76]:
 for j in range(10):face(x-7,6+j*3,14,1.4,27)
 for i in [-6,0,6]:face(x+i-.75,6,1.5,30,59)
for y in [2,36]:face(18,y,72,4,93)
for x in [32,54,76]:
 for i in [-6,0,6]:
  u=x+i;y=6 if not i else 8;Y=34 if not i else 36
  w,W=(2,1.25) if not i else (1.25,2)
  path2([(u-w,y),(u+w,y),(u+W,Y),(u-W,Y),(u-w,y)],93,'DETAIL')
for y,t in [(29,31),(60,32),(98,33)]:lead(7,y,23,y,t)
lead(166,7,108.0,18.02,311);lead(166,38,107.8,50.6,321)
lead(166,59,113.8,50.6,322);lead(166,81,110,91,333)
lead(29,68,69,77,334)
finish()

# 4 manifold
start(4,103)
R(18,4,144,95)
S=[45,90,135];D=[x+d for x in S for d in [-13,13]]
def gapline(y,start,end,gaps):
 last=start
 for x,w in gaps:
  L(last,y,x-w,y);last=x+w
 L(last,y,end,y)
P((24,18),(24,9),(156,9),(156,18))
P((24,85),(24,94),(156,94),(156,85))
gapline(18,24,156,[(x,3.6) for x in D])
gapline(85,24,156,[(x,4.05) for x in S])
for x in S:
 P((x-4.05,85),(x-2.7,24),(x+2.7,24),(x+4.05,85))
 A(x,68,x,52)
 if x!=90:
  R(x-5,80,10,4);R(x-1,80,2,4,'DETAIL')
 for d in [-1,1]:
  a=x+d*13
  P((a-3.6,18),(a-2.25,78),(a+2.25,78),(a+3.6,18))
  A(a,44,a,27)

C(149,13.5,2.7);C(31,89.5,2.7)
T(82,13.5,334);T(98,89.5,333)
lead(9,14,31.6,26,332);lead(9,62,42,60,331)
lead(9,82,41,82,52);lead(171,82,139,82,52)
T(9,90,'IN',3.7);A(14,89.5,27,89.5)
T(172,13.5,'OUT',3.7);A(153,13.5,166,13.5)
A(171,53,171,36);T(171,31,'Y')
chain(45,71,45,98);T(63,81.5,'图7',3.6)
for y in [71,98]:A(45,y,39,y,'CUT',2.3);T(36,y,'C',3.6)
finish()
#5 A-A section
start(5,98)
for x,u,t in [(10,50,12),(50,130,11),(130,170,13)]:R(x,15,u-x,11);T((x+u)/2,20.5,t)
for x,w,t in [(10,25,42),(35,110,41),(145,25,42)]:
 R(x,26,w,5);T(x+w/2,28.5,t,3.7)
B(10,31,160,2.5,3)
cent=[40,90,140]
P((10,55),(10,33.5),(170,33.5),(170,55))
gapline(55,10,170,[(x,17) for x in cent])
for x in cent:
 P((x-17,55),(x-17,42),(x+17,42),(x+17,55))
 for d in [-1,1]:
  a=x+14*d;A(x+2*d,47.5,a,47.5);A(a,49,a,69)
 A(x,69,x,44.5)
openings=[(x+j,2 if j else 1.5) for x in cent for j in [-14,0,14]]
for y in [55,60]:gapline(y,10,170,openings)
last=10
for x,w in openings:
 hashbox(last,55,x-w-last,5,3,True)
 for d in [-1,1]:L(x+w*d,55,x+w*d,60)
 last=x+w
hashbox(last,55,170-last,5,3,True)
P((10,55),(10,80),(170,80),(170,55))
gapline(60,10,170,[(x,3.5) for x,w in openings])
for x,w in openings:P((x-3.5,60),(x-3.5,73),(x+3.5,73),(x+3.5,60))
for x,t in [(50,14),(130,15)]:
 dash(x,26,x,55);T(x,11,t)
dim(40,90,7,'5',14);dim(90,140,7,'5',14)
for x,t in [(65,312),(115,312)]:T(x,48,t,3.6)
lead(8,89,25,64,332);lead(43,90,40,72,331)
lead(62,90,74.5,57,322);lead(100,90,91,58,321)
lead(166,90,156,67,332)
lead(7,5,12,32,43)
detail(120.5,13,46,63,'II',139,86,'图9');T(90,38,31,4);T(65,71,33);T(115,71,33)
finish()
#6 plate and channel detail
start(6,102)
for x in [7,95]:R(x,12,78,79)
T(46,6,'(a)  射流板32  俯视图',4.1);T(134,6,'(b)  底板31  透视投影',4.1)
for x in [21,46,71]:
 R(x-.75,15,1.5,73)
 for d in [-7,7]:R(x+d-1,15,2,73)
 for j in range(30):
  R(x+88-8.5,15.6+2.43*j,17,1.215,'DETAIL')
for x in [109,134,159]:
 for d in [-7,0,7]:dash(x+d,14,x+d,89,2.5)
lead(28,97,21,86,321);lead(54,97,53,86,322)
lead(111,97,114,86.5,311);lead(149,97,146.5,85,312)
detail(148,49.0,22,2.45,'III',164,97,'图9')
finish()
# 7 section of annular seat and replaceable inserts
start(7,92)
# body, horizontal inlet from left, cap between upper and lower
P((10,35),(10,21),(41,21),(41,35),(10,35))
P((89,21),(117,21),(117,60),(73,60),(73,54),(89,54),(89,21))
P((10,45),(41,45),(41,54),(57,54),(57,68),(117,68),(117,85),(10,85),(10,45))
R(31,9,68,8)
for x in (35,95):
 R(x-2,6,4,3);R(x-1,17,2,12,'DETAIL')
B(41,17,7,18,3);B(41,45,7,2,2);B(82,17,7,30,3)
for x in (44.5,85.5):C(x,26,2.2)
R(48,17,34,8)
for x in [45,80]:R(x,51,5,3)
B(41,47,21,4,2.6,True);B(68,47,21,4,2.6,True)
A(15,40,58,40);A(65,34,65,62);A(70,64,111,64)
T(24,31,333);T(104,56,331)
T(16,9,'C-C');T(65,13,53);T(25,72,51)
lead(5,56,45,49,52);lead(109,35,85,26,55)
lead(35,78,47,52,54)
for y,r,label in [(24,4,'(a)'),(67,6,'(b)')]:
 C(149,y,15);C(149,y,r);T(172,y,label,3.7)
 dash(130,y,168,y);dash(149,y-18,149,y+18)
finish()

#8 alternatives
start(8,83)
for i,x in enumerate([4,63,122]):
 T(x+26,5,'('+chr(97+i)+')  '+['绝缘成形式','包覆金属式','一体延伸式'][i],4.3)
 R(x+2,33,36,5);T(x+18,35.5,20,3.6)
 R(x+2,26,8,7);T(x+6,29.5,23,3.6)
 R(x+22,23,15,10);T(x+29.5,28,22,3.7)
 B(x+22,19,15,4,2.5)
 B(x+2,38,36,1.7,2.15,True)
 T(x+10,79,24,4);P((x+7,79),(x-1,79),(x-1,38.85),(x+4,38.85),k='MARK');C(x+4,38.85,.4,'MARK')
 R(x+1,39.7,38,9);T(x+19,44.2,10)
 B(x+1,48.7,38,3)
 if i==2:P((x+41,66),(x,66),(x,51.7),(x+41,51.7))
 else:R(x,51.7,41,14.3)
 T(x+16,58.5,31)
 R(x,66,41,7);T(x+16,69.5,33,3.8)
 gap=3 if i==1 else 0
 if i==1:
  B(x+41,57,3,8,2)
  P((x+20,18),(x+44,18),(x+44,54),k='DETAIL')
  P((x+20,12),(x+51,12),(x+51,66),(x+45,66),k='DETAIL')
 P((x+20,19),(x+20,11),(x+52,11),(x+52,66),(x+41+gap,66))
 if i==2:
  P((x+41,51.7),(x+45,51.7),(x+45,19),(x+20,19))
 else:P((x+41+gap,66),(x+41+gap,56),(x+45,56),(x+45,19),(x+20,19))
 lead(x+8,14,x+24,21,61)
 T(x+48.5,38,60,3.7)
 if i==1:lead(x+34,79,x+42.5,62,62)
 if i==2:lead(x+33,79,x+45,61,63)
finish()
#9 direct and offset, expanded groove
start(9,91)
for j,x in enumerate([5,94]):
 T(x+40,3.7,'(a)  外偏剖视' if not j else '(b)  正对剖视',4)
 R(x,11,80,10)
 xx=x+40 if j else x+24
 L(xx,11,xx,21);T(x+10,16,11);T(x+64,16,13)
 dash(xx,21,xx,49 if j else 58)
 T(xx-6,8,15,3.7)
 for a in [3,34,71]:
  w=6 if a!=34 else 12
  if a==34:w=12
 for a,w in [(3,6),(37,6),(71,6)]:
  for u in [a,a+w]:L(x+u,36,x+u,48)
 for a,b in [(0,3),(9,37),(43,71),(77,80)]:
  B(x+a,36,b-a,7,3,True)
 P((x,36),(x,21),(x+80,21),(x+80,36))
 P((x,36),(x,48),(x+3,48));P((x+77,48),(x+80,48),(x+80,36))
 A(x+41.4 if j else x+40,48,x+41.4 if j else x+40,26)
 A(x+36,28,x+6,28);A(x+44,28,x+74,28)
 for a in [6,74]:A(x+a,30,x+a,49)
 T(x+6,53,322);T(x+40,53,321);T(x+74,53,322)
 if not j:dim(xx,x+40,60,'1',56)
 else:T(xx,58,'0',3.7)
 T(x+40,66,'(c)  直槽平面图' if not j else '(d)  扩宽槽平面图',4)
 for r in [35,45]:dash(x+r,69,x+r,89,2)
 if j:
  P((x+5,75),(x+29,75),(x+33,73),(x+47,73),(x+51,75),(x+75,75),(x+75,83),(x+51,83),(x+47,85),(x+33,85),(x+29,83),(x+5,83),(x+5,75))
 else:R(x+5,75,70,8)
 T(x+17,79,311,3.7)
finish()
#10 refrigeration circuit
start(10,84)
C(22,40,10)
P((16,45),(22,32),(28,45),(16,45))
T(8,40,81)
P((22,30),(22,12),(54,12));A(29,12,47,12)
R(54,5,39,14);P((54,12),(61,12),(65,8),(71,16),(77,8),(83,16),(87,12),(93,12))
T(73.5,24,82)
P((93,12),(150,12),(150,32));A(100,12,116,12);A(150,18,150,29)
L(108,12,108,32);C(108,12,.8)
for x,t in [(108,80),(150,83)]:
 P((x-6,32),(x+6,32),(x-6,42),(x+6,42),(x-6,32))
 T(x+12,37,t)
 A(x,42,x,50)
 R(x-17,50,34,13);L(x,63,x,74)
T(150,56.5,84)
T(85,56.5,30);T(99,46,'IN',3.7);T(98,69,'OUT',3.7)
for x in [100,108,116]:A(x,53,x,60,z=1.35)
L(97,53,119,53,'DETAIL');L(97,60,119,60,'DETAIL')
P((150,74),(22,74),(22,50));C(108,74,.8)
A(140,74,123,74);A(74,74,42,74);A(22,70,22,55)
T(57,68,85);T(110,7,'R134a')
finish()

start(1,112)
N='Fig01'
def flat(x,y,z):
 return 90+.72*(x*math.cos(.4)+y*math.sin(.4)),56-.72*((z-60)*math.cos(.25)+(y*math.cos(.4)-x*math.sin(.4))*math.sin(.25))
for seg in json.loads(Path('work/lines.json').read_text()):
 P(*[(90+.72*x,56-.72*(y-60*math.cos(.25))) for x,y in seg],k='HATCH')
labels=[
('60  绕边导热件',12,9,133,1,5),
('20  采样板',-34,-5,107,-1,13),
('24  绝缘贴合膜',32,-7,95.68,1,32),
('70  共用紧固件',-35,-37.9,103,-1,24),
('10  分流器',-56,-8,80,-1,37),
('40  绝缘导热层',39,0,61.5,1,53),
('31  微通道底板',-40,-12,44,-1,65),
('32  射流板',40,-12,25.5,1,79),
('33  歧管本体',-39,-13,7,-1,90),
('52  节流片',5,-15, -5,1,106),
('53  压盖',-5,-15,-13.5,-1,108)]
spec=[]
for label,x,y,z,d,ty in labels:
 u,v=flat(x,y,z);tx=160 if d==1 else 20;stop=tx-d*17
 T(tx,ty,label,4.35)
 elbow=u+d*min(abs(u-stop)*.5,9)
 P((stop,ty),(elbow,ty),(u,v),k='MARK')
 C(u,v,.5,'MARK')
 spec.append([label,tx,ty,stop,elbow,u,v])
Path('work/labels.json').write_text(json.dumps(spec),'utf8')
finish()
