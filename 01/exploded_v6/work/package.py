from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
from docx import Document
from docx.oxml.ns import qn
import re
o=Path('output');d=Document(next(o.glob('*.docx')))
assert len(d.tables)==2 and len(d.inline_shapes)==14
r=d.inline_shapes[0]._inline.graphic.graphicData.pic.blipFill.blip.get(qn('r:embed'))
assert d.part.related_parts[r].blob==(o/'PNG/Fig01_color.png').read_bytes()
assert not any(re.search('图1[(（]',p.text) for p in d.paragraphs)
for ext in ['dwg','dxf','svg','png']:
 files=list((o/ext.upper()).glob('*.'+ext))
 print(ext,len(files))
 assert len(files)==dict(dwg=15,dxf=15,svg=14,png=17)[ext]
dest=o/'整体爆炸图版_交底书与可编辑附图.zip'
with ZipFile(dest,'w',ZIP_DEFLATED) as z:
 for f in o.rglob('*'):
  if f.is_file() and f.suffix.lower() in ['.dwg','.dxf','.svg','.png','.docx','.pdf','.txt'] and not f.name.startswith('~'): z.write(f,f.relative_to(o).as_posix())
with ZipFile(dest) as z:print(dest,len(z.namelist()),z.testzip())

