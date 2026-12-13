from pathlib import Path
import csv,statistics,zipfile,io,re,html,json
from datetime import date
R=Path(__file__).resolve().parents[1]
OUT=R/'.tmp-shap-edit'
esc=html.escape
series={pid:[] for pid in ['30498','17443']}
for row in csv.DictReader(open(R/'data/raw/full/pageviews.csv',encoding='utf-8')):
    if row['page_id'] in series and row['date'].startswith('2024-'):
        series[row['page_id']].append((row['date'],int(row['views'])))
for pid,rows in series.items():
    rows.sort();assert len(rows)==366

def workbook(rows):
    med=statistics.median(v for d,v in rows)
    xmlrows=['<row r="1"><c r="A1" t="inlineStr"><is><t>Data</t></is></c><c r="B1" t="inlineStr"><is><t>Visites / mediana 2024</t></is></c><c r="C1" t="inlineStr"><is><t>Mediana</t></is></c></row>']
    for i,(d,v) in enumerate(rows,2):
        serial=(date.fromisoformat(d)-date(1899,12,30)).days
        xmlrows.append(f'<row r="{i}"><c r="A{i}"><v>{serial}</v></c><c r="B{i}"><v>{v/med}</v></c><c r="C{i}"><v>1</v></c></row>')
    files={'[Content_Types].xml':'<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/><Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/></Types>',
    '_rels/.rels':'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/></Relationships>',
    'xl/workbook.xml':'<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets><sheet name="Dades" sheetId="1" r:id="rId1"/></sheets></workbook>',
    'xl/_rels/workbook.xml.rels':'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/></Relationships>',
    'xl/worksheets/sheet1.xml':'<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetData>'+''.join(xmlrows)+'</sheetData></worksheet>'}
    b=io.BytesIO()
    with zipfile.ZipFile(b,'w',zipfile.ZIP_DEFLATED) as z:
        for n,t in files.items():z.writestr(n,t)
    return b.getvalue()

def cache(vals,fmt='General'):
    return f'<c:numCache><c:formatCode>{fmt}</c:formatCode><c:ptCount val="{len(vals)}"/>'+''.join(f'<c:pt idx="{i}"><c:v>{v}</c:v></c:pt>' for i,v in enumerate(vals))+'</c:numCache>'
def chart(rows,color):
    med=statistics.median(v for d,v in rows)
    dates=[(date.fromisoformat(d)-date(1899,12,30)).days for d,v in rows]
    s=[]
    for idx,vals,col,c in [(0,[1]*len(rows),'C','AAB2BA'),(1,[v/med for d,v in rows],'B',color)]:
        s.append(f'<c:ser><c:idx val="{idx}"/><c:order val="{idx}"/><c:tx><c:v>{"Mediana" if idx==0 else "Visites relatives"}</c:v></c:tx><c:spPr><a:ln w="{16000 if idx==0 else 24000}"><a:solidFill><a:srgbClr val="{c}"/></a:solidFill>'+('<a:prstDash val="dash"/>' if idx==0 else '')+'</a:ln></c:spPr><c:marker><c:symbol val="none"/></c:marker><c:cat><c:numRef><c:f>Dades!$A$2:$A$367</c:f>'+cache(dates,'mmm')+'</c:numRef></c:cat><c:val><c:numRef><c:f>Dades!$'+col+'$2:$'+col+'$367</c:f>'+cache(vals)+'</c:numRef></c:val><c:smooth val="0"/></c:ser>')
    tx='<c:txPr><a:bodyPr/><a:lstStyle/><a:p><a:pPr><a:defRPr sz="1300"><a:solidFill><a:srgbClr val="536775"/></a:solidFill><a:latin typeface="Aptos"/></a:defRPr></a:pPr><a:endParaRPr lang="ca-ES"/></a:p></c:txPr>'
    return ('<c:chartSpace xmlns:c="http://schemas.openxmlformats.org/drawingml/2006/chart" xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><c:lang val="ca-ES"/><c:chart><c:autoTitleDeleted val="1"/><c:plotArea><c:layout/><c:lineChart><c:grouping val="standard"/>'+''.join(s)+'<c:axId val="100"/><c:axId val="200"/></c:lineChart>'
    +'<c:dateAx><c:axId val="100"/><c:scaling><c:orientation val="minMax"/><c:max val="45657"/><c:min val="45292"/></c:scaling><c:axPos val="b"/><c:numFmt formatCode="mmm" sourceLinked="0"/><c:majorTickMark val="none"/><c:tickLblPos val="nextTo"/>'+tx+'<c:crossAx val="200"/><c:crosses val="autoZero"/><c:baseTimeUnit val="days"/><c:majorUnit val="2"/><c:majorTimeUnit val="months"/></c:dateAx>'
    +'<c:valAx><c:axId val="200"/><c:scaling><c:orientation val="minMax"/><c:max val="26"/><c:min val="0"/></c:scaling><c:axPos val="l"/><c:majorGridlines><c:spPr><a:ln w="6000"><a:solidFill><a:srgbClr val="E5E8EB"/></a:solidFill></a:ln></c:spPr></c:majorGridlines><c:numFmt formatCode="0&quot;×&quot;" sourceLinked="0"/><c:majorTickMark val="none"/><c:tickLblPos val="nextTo"/>'+tx+'<c:crossAx val="100"/><c:crosses val="autoZero"/><c:crossBetween val="between"/><c:majorUnit val="5"/></c:valAx></c:plotArea><c:plotVisOnly val="1"/></c:chart><c:spPr><a:solidFill><a:srgbClr val="FFFFFF"/></a:solidFill><a:ln><a:noFill/></a:ln></c:spPr>'+tx+'<c:externalData r:id="rId1"><c:autoUpdate val="0"/></c:externalData></c:chartSpace>').encode()
def textbox(id,text,x,y,w,h,size=18,color='203849',bold=False):
    return f'<p:sp><p:nvSpPr><p:cNvPr id="{id}" name="Text {id}"/><p:cNvSpPr txBox="1"/><p:nvPr/></p:nvSpPr><p:spPr><a:xfrm><a:off x="{int(x*914400)}" y="{int(y*914400)}"/><a:ext cx="{int(w*914400)}" cy="{int(h*914400)}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:noFill/></p:spPr><p:txBody><a:bodyPr lIns="0" rIns="0" tIns="0" bIns="0"/><a:lstStyle/><a:p><a:r><a:rPr lang="ca-ES" sz="{size*100}" b="{int(bold)}"><a:solidFill><a:srgbClr val="{color}"/></a:solidFill><a:latin typeface="Aptos"/></a:rPr><a:t>{esc(text)}</a:t></a:r></a:p></p:txBody></p:sp>'
def frame(id,rid,x):
    return f'<p:graphicFrame><p:nvGraphicFramePr><p:cNvPr id="{id}" name="Visites diàries"/><p:cNvGraphicFramePr/><p:nvPr/></p:nvGraphicFramePr><p:xfrm><a:off x="{int(x*914400)}" y="2240280"/><a:ext cx="5212080" cy="3108960"/></p:xfrm><a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/chart"><c:chart xmlns:c="http://schemas.openxmlformats.org/drawingml/2006/chart" r:id="{rid}"/></a:graphicData></a:graphic></p:graphicFrame>'
note='Dos exemples descriptius de 2024, no una comparació representativa dels dominis. Tour de France (page_id 30498) i Kate Bush (17443). Visites diàries dividides per la mediana de cada pàgina en 2024. Mateixos eixos, sense suavitzat ni retall dels màxims. Font: data/raw/full/pageviews.csv i articles.csv. La normalització és descriptiva, no el llindar que defineix els pics.'
for path in (R/'final_presentacio').glob('*.pptx'):
    with zipfile.ZipFile(path) as z: d={n:z.read(n) for n in z.namelist()}
    import shutil
    shutil.copy2(path,OUT/(path.stem+'.before-visits.pptx'))
    # Resolve actual display order; the two saved deck versions use different part numbering.
    import xml.etree.ElementTree as E
    rels=E.fromstring(d['ppt/_rels/presentation.xml.rels'])
    mapping={el.get('Id'):'ppt/'+el.get('Target').lstrip('/') for el in rels}
    pres=d['ppt/presentation.xml'].decode()
    items=re.findall(r'<p:sldId\b[^>]*/>',pres)
    assert len(items)==13
    parts=[mapping[re.search(r'r:id="([^"]+)"',t).group(1)] for t in items]
    for i,n in enumerate(parts,1):
        text=d[n].decode()
        text=re.sub(r'(?<=>)\d{2} / 13(?=<)',f'{i if i<=3 else i+1:02} / 14',text)
        # Older variant uses bare slide numbers in the footer.
        if ' / 14' not in text: text=re.sub(r'(<a:t>)'+str(i)+r'(</a:t>)',lambda m:m[1]+str(i if i<=3 else i+1)+m[2],text)
        d[n]=text.encode()
    template=d[parts[7]].decode()
    template=template.replace('Un pic que el model global no anticipa','Dos exemples de visites diàries').replace('GRÀFIC DE CASCADA SHAP','VISITES DIÀRIES · 2024')
    template=re.sub(r'\d{2} / 14','04 / 14',template)
    template=re.sub(r'<p:pic>.*?</p:pic>','',template,flags=re.S)
    additions=textbox(30,'Tour de França · esport',.85,1.92,5.6,.38,20,bold=True)+textbox(31,'Kate Bush · música',6.9,1.92,5.6,.38,20,bold=True)
    additions+=frame(32,'rId2',.75)+frame(33,'rId3',6.8)
    additions+=textbox(34,'Pujada sostinguda al voltant del juliol',1.0,5.92,5.5,.4,16)+textbox(35,'Pujades puntuals i més separades',7.0,5.92,5.5,.4,16)
    additions+=textbox(36,'Visites / mediana de cada pàgina el 2024 · 1× = nivell habitual · Mateixa escala',.85,6.52,11.8,.28,13,color='536775')
    additions+=textbox(37,'Dos exemples concrets; no representen tot el seu àmbit.',.85,6.86,11.8,.27,12,color='536775')
    template=template.replace('</p:spTree>',additions+'</p:spTree>')
    num=max(int(re.search(r'slide(\d+)\.xml$',n).group(1)) for n in d if re.match(r'ppt/slides/slide\d+\.xml$',n))+1
    newpart=f'ppt/slides/slide{num}.xml';d[newpart]=template.encode()
    relroot='http://schemas.openxmlformats.org/package/2006/relationships';typ='http://schemas.openxmlformats.org/officeDocument/2006/relationships/'
    d[f'ppt/slides/_rels/slide{num}.xml.rels']=(f'<Relationships xmlns="{relroot}"><Relationship Id="rId1" Type="{typ}slideLayout" Target="../slideLayouts/slideLayout1.xml"/><Relationship Id="rId2" Type="{typ}chart" Target="../charts/visits-sport.xml"/><Relationship Id="rId3" Type="{typ}chart" Target="../charts/visits-music.xml"/><Relationship Id="rId4" Type="{typ}notesSlide" Target="../notesSlides/visits-notes.xml"/></Relationships>').encode()
    for key,pid,color in [('sport','30498','6844E0'),('music','17443','007D91')]:
        d[f'ppt/charts/visits-{key}.xml']=chart(series[pid],color)
        d[f'ppt/embeddings/visits-{key}.xlsx']=workbook(series[pid])
        d[f'ppt/charts/_rels/visits-{key}.xml.rels']=(f'<Relationships xmlns="{relroot}"><Relationship Id="rId1" Type="{typ}package" Target="../embeddings/visits-{key}.xlsx"/></Relationships>').encode()
    d['ppt/notesSlides/visits-notes.xml']=(f'<p:notes xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"><p:cSld><p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr/>'+textbox(2,note,1,1,6,6,12)+'</p:spTree></p:cSld></p:notes>').encode()
    d['ppt/notesSlides/_rels/visits-notes.xml.rels']=(f'<Relationships xmlns="{relroot}"><Relationship Id="rId1" Type="{typ}slide" Target="../slides/slide{num}.xml"/></Relationships>').encode()
    maxid=max(int(re.search(r'\bid="(\d+)"',t).group(1)) for t in items)
    rid='rIdVisitsComparison'
    pres=pres.replace(items[2],items[2]+f'<p:sldId id="{maxid+1}" r:id="{rid}"/>')
    d['ppt/presentation.xml']=pres.encode()
    d['ppt/_rels/presentation.xml.rels']=d['ppt/_rels/presentation.xml.rels'].replace(b'</Relationships>',f'<Relationship Id="{rid}" Type="{typ}slide" Target="slides/slide{num}.xml"/></Relationships>'.encode())
    ct=d['[Content_Types].xml'].decode()
    extra=f'<Override PartName="/{newpart}" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slide+xml"/><Override PartName="/ppt/notesSlides/visits-notes.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.notesSlide+xml"/>'
    for key in ['sport','music']:extra+=f'<Override PartName="/ppt/charts/visits-{key}.xml" ContentType="application/vnd.openxmlformats-officedocument.drawingml.chart+xml"/>'
    if 'Extension="xlsx"' not in ct:extra+='<Default Extension="xlsx" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"/>'
    d['[Content_Types].xml']=ct.replace('</Types>',extra+'</Types>').encode()
    for n,b in d.items():
        if n.endswith('.xml') or n.endswith('.rels'):E.fromstring(b)
    with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED) as z:
        for n,b in d.items():z.writestr(n,b)
    print('Added native charts',path.name)
