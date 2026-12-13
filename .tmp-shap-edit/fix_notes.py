from pathlib import Path
import zipfile,re,html
root=Path(__file__).resolve().parents[1]
note='Mateix cas que el model global: Billie Jean King Cup, 12/11/2025. El local dona un 53,63 % i el global un 70,86 %. Tots dos alerten abans del pic del 13/11/2025. El trànsit de la mateixa setmana de l’any anterior és el senyal més fort, però pesa menys al local. SHAP exacte en log-odds, amb les mateixes 256 files de referència d’entrenament, seleccionades amb seed 42.'
for path in (root/'final_presentacio').glob('*.pptx'):
    with zipfile.ZipFile(path) as z: content={n:z.read(n) for n in z.namelist()}
    with zipfile.ZipFile(root/'.tmp-shap-edit'/f'{path.stem}.original.pptx') as z:
        for n in z.namelist():
            if n.startswith('ppt/notesSlides/') and n.endswith('.xml'):
                text=z.read(n).decode()
                if 'Australian Open' in text:
                    text=re.sub(r'<a:t>[^<]*Australian Open[^<]*</a:t>',lambda m:'<a:t>'+html.escape(note)+'</a:t>',text)
                    content[n]=text.encode()
    for dest in [path,root/'.tmp-shap-edit'/path.name]:
        with zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED) as z:
            for n,b in content.items():z.writestr(n,b)
