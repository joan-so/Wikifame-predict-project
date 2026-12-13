# Guió de presentació · The Dynamics of Fame

**Durada prevista: 7 minuts.** Els temps indiquen quan començar i acabar cada diapositiva. Les indicacions en cursiva són per a qui presenta.

## 1. Predicció de pics de visites · 0:00–0:22 (Victor)

Imagineu que treballeu en un mitjà. Podeu anticipar quins temes despertaran prou interès aquesta setmana per preparar-hi un article avui? Ho hem estudiat amb les visites a 150 articles de la Viquipèdia en anglès i hem simulat què hauria passat si dos mitjans haguessin utilitzat les alertes.

## 2. Anticipar l’inici d’un pic · 0:22–1:05 (Victor)

Cada dia prediem si començarà un pic en els set dies següents. Definim un dia alt quan les visites superen el més gran de dos valors: el doble de la mediana o la mediana més tres rangs interquartílics. Tots dos es calculen amb els trenta dies previs. El pic comença el primer dia alt de la ratxa.

*Assenyaleu la fórmula, l’alerta i l’inici del pic al gràfic.*

En aquest cas, el model va alertar el 12 de novembre. Les visites van superar el llindar l’endemà i hi van quedar cinc dies seguits.

*Assenyaleu la línia temporal.*

Amb el 2022 construïm l’historial, amb el 2023 i el 2024 entrenem, i el 2025 el dividim entre validació i prova.

## 3. Els cinc dominis · 1:05–1:18 (Joan)

*Mostreu els cinc dominis i deixeu que el públic llegeixi els exemples.*

El nostre dataset consta de 150 pagines de la wikipedia de 5 ambits:  esport ,ciencia i tecnologia, cinema i televisio, musica i politica. 


## 4. Els pics segueixen calendaris diferents · 1:18–1:36 (Joan)

*Assenyaleu els quatre pics del Tour de France i els màxims dispersos de Radiohead.*

Al analitzar les dades, ens vem adonar que per cada ambit les visites canviaven bastant, i vem pensar que tenia sentit aprofitar la informacio del ambit per obtenir millors resultats

## 5. Model global i models per domini · 1:36–1:58 (Joan)

*Assenyaleu les dues configuracions.*

Per aixo vem fer dos models un global i un segon model que consta de 5 models locals, un per cada domini

## 6. Resultats en els 150 articles · 1:58–2:46 (Joan)

Hem utilitzat dos tipus de models: Gradient Boosting i Random Forest, tant globals com locals.

Com a baseline, hem utilitzat l’augment recent: una pauta senzilla que dona més risc quan les visites estan pujant.

El Gradient Boosting global, com veiem, es el que aconsegueix l’AP més alta, es a dir, que es el que funciona millor. 

Tot i que el baseline detecta més pics, també fa molts més avisos falsos. Així, no ens fixem només en quants pics detectem, sinó també en la qualitat dels avisos.

## 7. Cobertura per domini · 2:46–3:20 (Joan)

Ens va sobtar que el model global obtingués més bons resultats que els locals. Així, vam examinar cada àmbit idividualment.

Veiem que, en esport, es el unic ambit on el local anticipa més pics: 110, davant dels 106 del global.

Una possible explicació és que moltes competicions segueixen dates fixes i dinàmiques semblants. Això pot facilitar la feina d’un model específic d’aquest àmbit.

Tot i així, és una possible explicació, no una conclusió definitiva

## 8. Corbes PR i ROC · 3:20–3:46 (Victor)

Aquí veiem dues maneres d’avaluar el model segons el tall que escollim.

La primera compara quants casos amb pic detectem amb quants dels avisos que fem són bons.

La segona posa en relació quants casos amb pic detectem amb quants casos sense pic activen una falsa alarma.

El punt destacat indica el tall escollit amb les dades de validació: un 16,7 %. El vam escollir segons l’F1, que combina la qualitat dels avisos amb la capacitat de detectar casos amb pic.

## 9. SHAP del model global · 3:46–4:17 (Victor)

Comparem Lionel Messi el 2 de novembre de 2025, abans del pic del dia 9. El global dona un 12,14 %, per sota del llindar del 16,70 %, i no alerta. Tampoc va alertar en cap dels set dies previs al pic. La freqüència de pics aporta el senyal positiu més gran; el trànsit respecte del dia de la setmana resta puntuació. SHAP exacte en log-odds amb 256 files d’entrenament, seed 42.

## 10. SHAP del model local d’esport · 4:17–4:44 (Victor)

El model local avalua la mateixa pàgina i el mateix dia. Dona un 19,33 %, supera el seu llindar del 18,64 % i anticipa el pic set dies. La freqüència de pics és el senyal positiu principal en tots dos models; en el local pesen més el tipus de tema i la intensitat recent, i el valor base també és més alt. És un exemple dels pics que el local recupera en esport, on cobreix 110 de 123 davant de 106 del global. No implica superioritat general: el global obté millor AP agregada. Mateixa mostra de referència i escala SHAP que el global.

## 11. Simulació d’una decisió editorial · 4:44–5:18 (Victor)

Simulem com dos mitjans farien servir el model global. Cada dia revisem els temes per ordre de puntuació. El mitjà actua si arriba al llindar, té pressupost i fa almenys set dies que no actua sobre el mateix tema.

Cada article costa cent euros. Cada encert aporta tres-cents euros al mitjà petit i sis-cents al gran. Triem per a cada mitjà el llindar que dona més saldo en validació.

## 12. Llindars editorials a les corbes PR i ROC · 5:18–5:50 (Victor)

Aquí veiem que el llindar per generar una alerta depèn de les necessitats de cada mitjà.

El mitjà petit, com que té menys pressupost, és més exigent: utilitza un llindar del 39 % i prioritza les prediccions més fiables, encara que perdi alguns pics.

El mitjà gran utilitza un llindar del 25 %. Això li permet detectar més oportunitats, però també assumir més falses alertes. Aquests llindars es van escollir amb les dades de validació.

**Text anterior:**

*Assenyaleu els punts dels dos mitjans a la corba PR.*

Aquí situem els llindars editorials sobre les mateixes corbes de prova. Amb poc pressupost convé prioritzar la precisió. Al tall de 0,39, el mitjà petit se situa al 64 % de precisió i al 10 % de sensibilitat. El gran cobra més per encert i es pot permetre abaixar el tall a 0,25. Això implica un 39 % de precisió i un 24 % de sensibilitat. Són mètriques per finestra, abans d’aplicar les regles de publicació.

## 13. Resultats de la simulació · 5:50–6:32 (Joan)

D’aquesta simulació, ens quedem amb el fet que tots dos mitjans obtenen un saldo positiu, més que amb la quantitat exacta.

Els costos i els guanys són supòsits. Això no implica que passi el mateix en un mitjà de debò.

També veiem que el llindar escollit és clau: si és massa baix, fem molts avisos falsos; si és massa alt, se’ns escapen pics.

Així, la simulació apunta a una possible utilitat del model: amb uns fons limitats, ens dona una guia de quins temes poden tenir més visites.



## 14. Conclusions · 6:32–7:00 (Joan)

Com a conclusió, ens quedem amb aquestes idees.

Amb el model global, hem anticipat sis de cada deu pics avaluables.

El model global ha obtingut l’AP més alta, tot i que els models locals també han estat útils en alguns casos.

Finalment, en la simulació, tots dos mitjans obtenen un saldo positiu amb els supòsits que hem definit. Això no implica que passi el mateix en un mitjà de debò.

Així, el model ens dona una guia de quins temes poden tenir més visites i ens ajuda a decidir on posem l’atenció quan els fons són limitats.
