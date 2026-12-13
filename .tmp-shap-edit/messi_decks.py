import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'.tmp-shap-edit/deps'))
import json,zipfile,re,html,shutil
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
import xml.etree.ElementTree as ET
data=json.loads((ROOT/'.tmp-shap-edit/results.json').read_text())
config=json.loads((ROOT/'models/peak_full/selection.json').read_text())
labels=['Intensitat del trànsit recent','Visites del dia respecte del llindar',
        'Visites per al mateix dia de la setmana','Trànsit setmanal respecte de l’habitual',
        'Freqüència de pics en 365 dies','Intensitat la mateixa setmana de l’any anterior','Tipus de tema']
order=np.argsort(np.abs(data['global']['shap']))
def fmt(value,d=2): return f'{value:.{d}f}'.replace('.',',')
for kind in ['global','local']:
    result=data[kind]
    threshold=config['selected']['hist_gradient_boosting_'+kind]['metrics']['threshold']
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11})
    fig=plt.figure(figsize=(14,7.59),facecolor='white')
    ax=fig.add_axes([.49,.20,.43,.48])
    pos=result['base']
    ax.axvline(pos,color='#90a4b5',ls='--',lw=1)
    for y,j in enumerate(order):
        value=result['shap'][j]; end=pos+value
        sign=1 if value>=0 else -1
        head=min(.03,abs(value)*.35)
        color='#b12a58' if value>=0 else '#007d91'
        points=[(pos,y-.19),(end-sign*head,y-.19),(end,y),(end-sign*head,y+.19),(pos,y+.19)]
        ax.add_patch(Polygon(points,facecolor=color,edgecolor='none'))
        ax.text(max(pos,end)+.03,y,('+' if value>=0 else '−')+fmt(abs(value),3),color=color,va='center',weight='bold',fontsize=11)
        if y<6: ax.plot([end,end],[y+.2,y+.8],color='#9aabb8',lw=.8)
        pos=end
    ax.set_yticks(range(7),[labels[j] for j in order],fontsize=10)
    ax.tick_params(axis='y',length=0,pad=20,labelcolor='#203849')
    ax.tick_params(axis='x',labelsize=9,colors='#536c7c')
    ax.set_xlim(-3.1,-.8);ax.set_ylim(-.5,6.6)
    for side in ['top','right','left']: ax.spines[side].set_visible(False)
    ax.spines['bottom'].set_color('#6f7a83')
    ax.set_xlabel('Sortida bruta del model (log-odds)',fontsize=10,color='#203849')
    fig.text(.055,.92,'Lionel Messi',fontsize=24,weight='bold',color='#203849')
    fig.text(.055,.86,'Predicció el 02/11/2025 · Inici del pic el 09/11/2025',fontsize=12,color='#617f92')
    fig.text(.055,.80,'Valor base  '+fmt(result['base'],3),fontsize=12,color='#617f92')
    decision='SENSE ALERTA' if kind=='global' else 'ALERTA ENCERTADA'
    fig.text(.49,.80,f'Probabilitat  {fmt(result["probability"]*100)} % · Llindar  {fmt(threshold*100)} %',fontsize=12,weight='bold',color='#203849')
    fig.text(.49,.74,decision,fontsize=12,weight='bold',color='#007d91' if kind=='local' else '#b12a58')
    fig.text(.055,.085,'Mateix cas, escala i 256 files de referència d’entrenament per als dos models',fontsize=10,color='#617f92')
    fig.text(.055,.05,'SHAP exacte · Les contribucions se sumen en log-odds; no són punts percentuals',fontsize=10,color='#617f92')
    fig.savefig(ROOT/f'.tmp-shap-edit/messi-{kind}.png',dpi=160)
    plt.close(fig)

notes={
'global':'Comparem Lionel Messi el 2 de novembre de 2025, abans del pic del dia 9. El global dona un 12,14 %, per sota del llindar del 16,70 %, i no alerta. Tampoc va alertar en cap dels set dies previs al pic. La freqüència de pics aporta el senyal positiu més gran; el trànsit respecte del dia de la setmana resta puntuació. SHAP exacte en log-odds amb 256 files d’entrenament, seed 42.',
'local':'El model local avalua la mateixa pàgina i el mateix dia. Dona un 19,33 %, supera el seu llindar del 18,64 % i anticipa el pic set dies. La freqüència de pics és el senyal positiu principal en tots dos models; en el local pesen més el tipus de tema i la intensitat recent, i el valor base també és més alt. És un exemple dels pics que el local recupera en esport, on cobreix 110 de 123 davant de 106 del global. No implica superioritat general: el global obté millor AP agregada. Mateixa mostra de referència i escala SHAP que el global.'}

for deck in (ROOT/'final_presentacio').glob('*.pptx'):
    backup=ROOT/'.tmp-shap-edit'/f'{deck.stem}.before-messi.pptx'
    shutil.copy2(deck,backup)
    with zipfile.ZipFile(deck) as z: content={n:z.read(n) for n in z.namelist()}
    for kind,oldtitle,newtitle in [('global','Què explica una alerta encertada','Un pic que el model global no anticipa'),('local','El mateix cas amb el model local','El model local anticipa el mateix pic')]:
        found=[]
        for n,b in list(content.items()):
            if not (n.startswith('ppt/slides/slide') and n.endswith('.xml')): continue
            text=b.decode()
            if oldtitle not in text:continue
            found.append(n)
            content[n]=text.replace(oldtitle,newtitle).encode()
            rels=ET.fromstring(content[n.replace('slides/','slides/_rels/')+'.rels'])
            for rel in rels:
                target='ppt/'+rel.get('Target').removeprefix('../')
                if rel.get('Type').endswith('/image'):
                    content[target]=(ROOT/f'.tmp-shap-edit/messi-{kind}.png').read_bytes()
                if rel.get('Type').endswith('/notesSlide'):
                    raw=content[target].decode()
                    matches=list(re.finditer(r'<a:t>.*?</a:t>',raw,flags=re.S))
                    assert len(matches)>=2
                    m=matches[1]
                    content[target]=(raw[:m.start()]+'<a:t>'+html.escape(notes[kind])+'</a:t>'+raw[m.end():]).encode()
        assert len(found)==1,(deck,kind,found)
    with zipfile.ZipFile(deck,'w',zipfile.ZIP_DEFLATED) as z:
        for n,b in content.items():z.writestr(n,b)
    with zipfile.ZipFile(deck) as z:
        assert z.testzip() is None
        for n in z.namelist():
            if n.endswith('.xml') or n.endswith('.rels'): ET.fromstring(z.read(n))
    print('Updated',deck.name)
guio=ROOT/'final_presentacio/GUIO_PRESENTACIO.md'
text=guio.read_text(encoding='utf-8')
start=text.index('## 8. SHAP');end=text.index('## 10.',start)
text=text[:start]+'## 8. SHAP del model global · 3:46–4:17\n\n'+notes['global']+'\n\n## 9. SHAP del model local d’esport · 4:17–4:44\n\n'+notes['local']+'\n\n'+text[end:]
guio.write_text(text,encoding='utf-8')
