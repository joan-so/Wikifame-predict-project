from pathlib import Path
import zipfile,re,shutil,xml.etree.ElementTree as E
R=Path(__file__).resolve().parents[1]
ns={'a':'http://schemas.openxmlformats.org/drawingml/2006/main'}
for path in (R/'final_presentacio').glob('*.pptx'):
    shutil.copy2(path,R/'.tmp-shap-edit'/f'{path.stem}.before-baseline.pptx')
    with zipfile.ZipFile(path) as z:d={n:z.read(n) for n in z.namelist()}
    names=[n for n,b in d.items() if n.startswith('ppt/slides/slide') and n.endswith('.xml') and 'Freqüència històrica' in b.decode()]
    assert len(names)==1
    name=names[0];text=d[name].decode()
    if '<a:tbl>' in text:
        row=next(m for m in re.finditer(r'<a:tr\b.*?</a:tr>',text,re.S) if 'Freqüència històrica' in m[0])
        text=text[:row.start()]+text[row.end():]
        text=text.replace('Augment recent</a:t>','Augment recent (baseline)</a:t>')
        d[name]=text.encode()
        with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED) as z:
            for n,b in d.items():z.writestr(n,b)
        print('Updated native table',path.name)
        continue
    shapes=re.findall(r'<p:sp>.*?</p:sp>',text,re.S)
    def y(s):return int(re.search(r'<a:off\b[^>]*\by="(\d+)"',s)[1])
    old=next(s for s in shapes if 'Freqüència històrica' in s)
    recent=next(s for s in shapes if 'Augment recent' in s)
    yold,yrecent=y(old),y(recent);delta=yrecent-yold
    assert delta>0
    def edit(m):
        s=m[0]
        if '<a:off ' not in s:return s
        top=y(s)
        if top==yold or yold<top<yrecent:return ''
        if top==yrecent or yrecent<top<yrecent+delta:
            s=re.sub(r'(<a:off\b[^>]*\by=")\d+',lambda a:a[1]+str(top-delta),s,count=1)
        return s.replace('Augment recent</a:t>','Augment recent (baseline)</a:t>')
    updated=re.sub(r'<p:sp>.*?</p:sp>',edit,text,flags=re.S)
    assert 'Freqüència històrica' not in updated and '198/307' in updated
    E.fromstring(updated);d[name]=updated.encode()
    with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED) as z:
        for n,b in d.items():z.writestr(n,b)
    print('Updated',path.name)
