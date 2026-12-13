import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'.tmp-shap-edit/deps'))
import json, zipfile, shutil, re
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
import xml.etree.ElementTree as ET

data=json.loads((ROOT/'.tmp-shap-edit/results.json').read_text())
local=data['local']
labels=['Intensitat del trànsit recent','Visites del dia respecte del llindar',
        'Visites per al mateix dia de la setmana','Trànsit setmanal respecte de l’habitual',
        'Freqüència de pics en 365 dies','Intensitat la mateixa setmana de l’any anterior','Tipus de tema']
order=np.argsort(np.abs(data['global']['shap']))
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11})
fig=plt.figure(figsize=(14,7.59),facecolor='white')
ax=fig.add_axes([.49,.20,.43,.53])
pos=local['base']
ax.axvline(pos,color='#90a4b5',ls='--',lw=1)
for y,j in enumerate(order):
    value=local['shap'][j]; end=pos+value
    head=min(.07,abs(value)*.35)
    points=[(pos,y-.19),(end-head,y-.19),(end,y),(end-head,y+.19),(pos,y+.19)]
    ax.add_patch(Polygon(points,facecolor='#b12a58',edgecolor='none'))
    ax.text(end+.055,y,f'+{value:.3f}'.replace('.',','),color='#b12a58',va='center',weight='bold',fontsize=11)
    if y<6: ax.plot([end,end],[y+.2,y+.8],color='#9aabb8',lw=.8)
    pos=end
ax.set_yticks(range(7),[labels[j] for j in order],fontsize=10)
ax.tick_params(axis='y',length=0,pad=20,labelcolor='#203849')
ax.tick_params(axis='x',labelsize=9,colors='#536c7c')
ax.set_xlim(-3.1,2.4); ax.set_ylim(-.5,6.6)
for side in ['top','right','left']: ax.spines[side].set_visible(False)
ax.spines['bottom'].set_color('#6f7a83')
ax.set_xlabel('Sortida bruta del model (log-odds)',fontsize=10,color='#203849')
fig.text(.055,.91,'Billie Jean King Cup',fontsize=23,weight='bold',color='#203849')
fig.text(.055,.85,'Alerta el 12/11/2025 · Inici del pic el 13/11/2025',fontsize=12,color='#617f92')
fig.text(.055,.79,f'Valor base  {local["base"]:.3f}'.replace('.',','),fontsize=12,color='#617f92')
fig.text(.49,.79,'Sortida bruta  0,145 · Probabilitat  53,63 %',fontsize=12,weight='bold',color='#203849')
fig.text(.055,.085,'SHAP exacte sobre la sortida bruta · Les contribucions se sumen en log-odds',fontsize=11,color='#617f92')
fig.text(.055,.05,'Mateix cas i mateixes 256 files de referència d’entrenament que el model global',fontsize=10,color='#617f92')
image=ROOT/'.tmp-shap-edit/shap-esport-local.png'
fig.savefig(image,dpi=160)
plt.close(fig)

ns={'a':'http://schemas.openxmlformats.org/drawingml/2006/main','p':'http://schemas.openxmlformats.org/presentationml/2006/main'}
note=('Billie Jean King Cup, 12/11/2025. El model local dona un 53,63 %, davant del 70,86 % del global. '
      'Tots dos anticipen el pic del 13/11/2025. El senyal més fort és la intensitat del trànsit la mateixa '
      'setmana de l’any anterior: +1,100 log-odds al local i +1,294 al global. '
      'SHAP exacte per enumeració de les 128 coalicions de les set variables; mateixa mostra de 256 '
      'files d’entrenament, seed 42, per als dos models. Les contribucions no són punts percentuals. '
      'Fonts: models/peak_full/hist_gradient_boosting_local.joblib; reports/peak_full/test_predictions.csv.')
for deck in (ROOT/'final_presentacio').glob('*.pptx'):
    with zipfile.ZipFile(deck) as z: content={n:z.read(n) for n in z.namelist()}
    images=[n for n in content if n.endswith('shap-esport-local.png')]
    assert len(images)==1,(deck,images)
    backup=ROOT/'.tmp-shap-edit'/f'{deck.stem}.original.pptx'
    if not backup.exists(): shutil.copy2(deck,backup)
    content[images[0]]=image.read_bytes()
    changed=[]
    for name,value in list(content.items()):
        if name.startswith('ppt/slides/slide') and name.endswith('.xml'):
            text=value.decode('utf-8')
            if 'Un encert del model local' in text:
                text=text.replace('Un encert del model local d’esport','El mateix cas amb el model local')
                content[name]=text.encode('utf-8'); changed.append(name)
                relname=name.replace('slides/','slides/_rels/')+'.rels'
                rel=ET.fromstring(content[relname])
                for el in rel:
                    if el.attrib['Type'].endswith('/notesSlide'):
                        target='ppt/'+el.attrib['Target'].removeprefix('../')
                        doc=ET.fromstring(content[target])
                        for shape in doc.findall('.//p:sp',ns):
                            ph=shape.find('.//p:ph',ns)
                            if ph is not None and ph.get('type')=='body':
                                texts=shape.findall('.//a:t',ns)
                                if texts:
                                    texts[0].text=note
                                    for t in texts[1:]: t.text=''
                        content[target]=ET.tostring(doc,encoding='utf-8',xml_declaration=True)
    assert len(changed)==1,(deck,changed)
    temporary=ROOT/'.tmp-shap-edit'/deck.name
    with zipfile.ZipFile(temporary,'w',zipfile.ZIP_DEFLATED) as z:
        for n,b in content.items(): z.writestr(n,b)
    with zipfile.ZipFile(temporary) as z:
        assert z.testzip() is None
        for n in z.namelist():
            if n.endswith('.xml') or n.endswith('.rels'): ET.fromstring(z.read(n))
    shutil.copy2(temporary,deck)
    print('Updated',deck.name,changed,flush=True)

guio=ROOT/'final_presentacio/GUIO_PRESENTACIO.md'
text=guio.read_text(encoding='utf-8')
old='El model local d’esport va alertar sobre l’Australian Open un dia abans del pic, amb un 64,9 % de puntuació i un llindar del 18,6 %. El senyal més fort també va ser la intensitat del trànsit la mateixa setmana de l’any anterior. La freqüència de pics de l’últim any va fer baixar una mica la puntuació.'
new='Ara mirem la mateixa pàgina i el mateix dia: Billie Jean King Cup, el 12 de novembre de 2025. El model local dona un 53,63 %, davant del 70,86 % del global. Tots dos alerten abans del pic del dia 13. El senyal més fort torna a ser el trànsit de la mateixa setmana de l’any anterior, però pesa menys en el local. Els dos gràfics utilitzen les mateixes 256 files de referència i mostren les contribucions en log-odds.'
assert old in text
guio.write_text(text.replace(old,new),encoding='utf-8')
