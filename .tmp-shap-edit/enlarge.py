from pathlib import Path
import zipfile,re,shutil
ROOT=Path(__file__).resolve().parents[1]
# Reuse the verified values and chart generator, without changing slide content.
source=(ROOT/'.tmp-shap-edit/messi_decks.py').read_text(encoding='utf-8').split('\nnotes={')[0]
source=source.replace('figsize=(14,7.59)','figsize=(17,7.3)')
source=source.replace('[.49,.20,.43,.48]','[.46,.20,.49,.48]')
source=source.replace('fontsize=10','fontsize=12').replace('fontsize=11','fontsize=14')
source=source.replace('fontsize=12','fontsize=14').replace('labelsize=9','labelsize=12')
source=source.replace('fontsize=24','fontsize=26')
source=source.replace('fig.text(.49,','fig.text(.46,').replace('fig.text(.055,','fig.text(.025,')
exec(compile(source,'chart_generator','exec'))
for path in (ROOT/'final_presentacio').glob('*.pptx'):
    shutil.copy2(path,ROOT/'.tmp-shap-edit'/f'{path.stem}.before-enlarge.pptx')
    with zipfile.ZipFile(path) as z: content={n:z.read(n) for n in z.namelist()}
    for kind,title in [('global','Un pic que el model global no anticipa'),('local','El model local anticipa el mateix pic')]:
        slides=[n for n,b in content.items() if n.startswith('ppt/slides/slide') and n.endswith('.xml') and title in b.decode()]
        assert len(slides)==1
        name=slides[0]; text=content[name].decode()
        # Fill the existing white chart panel; preserve all other slide objects.
        def resize(m):
            pic=m.group(0)
            return re.sub(r'<a:xfrm>.*?</a:xfrm>', '<a:xfrm><a:off x="594360" y="1627632"/><a:ext cx="11000232" cy="4718304"/></a:xfrm>',pic,flags=re.S)
        text=re.sub(r'<p:pic>.*?</p:pic>',resize,text,flags=re.S)
        content[name]=text.encode()
        rels=ET.fromstring(content[name.replace('slides/','slides/_rels/')+'.rels'])
        for rel in rels:
            if rel.get('Type').endswith('/image'):
                target='ppt/'+rel.get('Target').removeprefix('../')
                content[target]=(ROOT/f'.tmp-shap-edit/messi-{kind}.png').read_bytes()
    with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED) as z:
        for n,b in content.items():z.writestr(n,b)
    with zipfile.ZipFile(path) as z: assert z.testzip() is None
    print('Enlarged',path.name)
