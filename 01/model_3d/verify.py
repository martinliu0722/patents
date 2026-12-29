import json,struct,math
from pathlib import Path
from OCP.STEPCAFControl import STEPCAFControl_Reader
from OCP.XCAFDoc import XCAFDoc_DocumentTool
from OCP.TDocStd import TDocStd_Document
from OCP.TCollection import TCollection_ExtendedString
from OCP.TDF import TDF_LabelSequence,TDF_Label
s=Path('output/ShuntCooling.glb').read_bytes()
magic,ver,size,l=struct.unpack('<4sIII',s[:16])
assert magic==b'glTF' and ver==2 and len(s)==size
data=json.loads(s[20:20+l]);assert len(data['meshes'])==40
assert data['buffers'][0]['byteLength']==size-28-l
for a in data['accessors']:
    v=data['bufferViews'][a['bufferView']]
    assert v['byteOffset']+v['byteLength']<=size-28-l
print('GLB',len(data['meshes']),'meshes')
doc=TDocStd_Document(TCollection_ExtendedString('BinXCAF'))
r=STEPCAFControl_Reader();r.ReadFile('output/ShuntCooling.step');assert r.Transfer(doc)
st=XCAFDoc_DocumentTool.ShapeTool_s(doc.Main());ct=XCAFDoc_DocumentTool.ColorTool_s(doc.Main())
roots=TDF_LabelSequence();st.GetFreeShapes(roots)
colors=TDF_LabelSequence();ct.GetColors(colors)
print('STEP',roots.Length(),'root(s)',st.NbComponents_s(roots.Value(1)),'groups',colors.Length(),'colors')
assert roots.Length()==1 and st.NbComponents_s(roots.Value(1))==11 and colors.Length()>10
