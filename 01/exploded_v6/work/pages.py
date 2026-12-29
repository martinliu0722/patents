import pypdfium2 as pdf
from PIL import Image
from pathlib import Path
p=pdf.PdfDocument(next(Path('output').glob('*.pdf')))
grid=Image.new('RGB',(4*286,((len(p)+3)//4)*402),'#ccc')
for k in range(len(p)):
 pg=p[k];txt=pg.get_textpage().get_text_range().strip().split('\r\n')[3:];print(k+1,len(''.join(txt)),''.join(txt)[:20],''.join(txt)[-14:])
 im=pg.render(scale=1.4).to_pil();im.save('work/p%d.png'%(k+1));grid.paste(im.resize((282,398)),(k%4*286,k//4*402))
grid.save('work/pages.png')
