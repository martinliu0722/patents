from pathlib import Path
s=Path('viewer.html').read_text('utf-8-sig')
for key,p in [('__LICENSE__','work/package/LICENSE'),('__THREE__','work/package/build/three.min.js'),('__MESH__','work/data.json')]:
    v=Path(p).read_text('utf8')
    if key=='__MESH__':v=v[:-1]+','+Path('work/section.json').read_text('utf8')[1:-1]+','+Path('work/longsection.json').read_text('utf8')[1:]
    s=s.replace(key,v)
Path('output/ShuntCooling.html').write_text(s,'utf8')
