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

Cada punt és un recompte diari. El Tour de France arriba al màxim anual al juliol els quatre anys. A Radiohead, el màxim cau en un mes diferent cada any. Per això comparem un model global amb models per domini.

## 5. Model global i models per domini · 1:36–1:58 (Joan)

*Assenyaleu les dues configuracions.*

Comparem dues configuracions. El model global aprèn dels cent cinquanta articles. Amb els models locals, cada domini té un model que aprèn dels seus trenta articles. En tots dos casos vam provar HistGradientBoosting i Random Forest amb les mateixes finestres de prova.

## 6. Resultats en els 150 articles · 1:58–2:46 (Joan)

L’HistGradientBoosting global va obtenir la millor precisió mitjana, o AP, amb un 0,287. Aquesta mètrica ens ajuda a veure si les finestres en què realment comença un pic queden ben situades al rànquing de puntuacions. Només un 8,1 % de les finestres són positives.

Amb el llindar fixat, el global va anticipar 187 dels 307 episodis avaluables i els models locals en van anticipar 163. Per cobrir un episodi n’hi ha prou amb una alerta durant els set dies previs. Si mirem les alertes diàries del global, el 27,1 % van ser encertades.

Una possible explicació és que, amb cinc vegades més articles, el global veu més exemples de senyals compartits entre dominis, com una pujada recent de visites.

## 7. Cobertura per domini · 2:46–3:20 ()

*Assenyaleu la fila d’esport i les dues últimes columnes.*

L’esport és l’únic domini on el model local va cobrir més pics: 110 de 123, davant dels 106 del global. Si mirem l’AP, en esport el global queda lleugerament per davant. La cobertura compta episodis amb el llindar triat, mentre que l’AP resumeix el rendiment de les prediccions diàries quan variem aquest llindar.

## 8. Corbes PR i ROC · 3:20–3:46 (Joan)

Cada punt correspon a un llindar. La PR compara sensibilitat, o quantes finestres positives detectem, i precisió, o quantes alertes encerten. La ROC compara sensibilitat i taxa de falsos positius.

*Assenyaleu el punt taronja.*

És el tall triat per F1 en validació. Amb aquest llindar detectem un 38,1 % de les finestres positives de prova.

## 9. SHAP del model global · 3:46–4:17

Comparem Lionel Messi el 2 de novembre de 2025, abans del pic del dia 9. El global dona un 12,14 %, per sota del llindar del 16,70 %, i no alerta. Tampoc va alertar en cap dels set dies previs al pic. La freqüència de pics aporta el senyal positiu més gran; el trànsit respecte del dia de la setmana resta puntuació. SHAP exacte en log-odds amb 256 files d’entrenament, seed 42.

## 10. SHAP del model local d’esport · 4:17–4:44

El model local avalua la mateixa pàgina i el mateix dia. Dona un 19,33 %, supera el seu llindar del 18,64 % i anticipa el pic set dies. La freqüència de pics és el senyal positiu principal en tots dos models; en el local pesen més el tipus de tema i la intensitat recent, i el valor base també és més alt. És un exemple dels pics que el local recupera en esport, on cobreix 110 de 123 davant de 106 del global. No implica superioritat general: el global obté millor AP agregada. Mateixa mostra de referència i escala SHAP que el global.

## 11. Simulació d’una decisió editorial · 4:44–5:18 (Victor)

Simulem com dos mitjans farien servir el model global. Cada dia revisem els temes per ordre de puntuació. El mitjà actua si arriba al llindar, té pressupost i fa almenys set dies que no actua sobre el mateix tema.

Cada article costa cent euros. Cada encert aporta tres-cents euros al mitjà petit i sis-cents al gran. Triem per a cada mitjà el llindar que dona més saldo en validació.

## 12. Llindars editorials a les corbes PR i ROC · 5:18–5:50 (Joan)

Aquí veiem que el llindar per generar una alerta depèn de les necessitats de cada mitjà.

El mitjà petit, com que té menys pressupost, és més exigent: utilitza un llindar del 39 % i prioritza les prediccions més fiables, encara que perdi alguns pics.

El mitjà gran utilitza un llindar del 25 %. Això li permet detectar més oportunitats, però també assumir més falses alertes. Aquests llindars es van escollir amb les dades de validació.

**Text anterior:**

*Assenyaleu els punts dels dos mitjans a la corba PR.*

Aquí situem els llindars editorials sobre les mateixes corbes de prova. Amb poc pressupost convé prioritzar la precisió. Al tall de 0,39, el mitjà petit se situa al 64 % de precisió i al 10 % de sensibilitat. El gran cobra més per encert i es pot permetre abaixar el tall a 0,25. Això implica un 39 % de precisió i un 24 % de sensibilitat. Són mètriques per finestra, abans d’aplicar les regles de publicació.

## 13. Resultats de la simulació · 5:50–6:32 (Joan)

Amb aquests llindars, els dos mitjans obtenen un saldo positiu durant el període de prova.

Més que quedar-nos amb les quantitats exactes, ens interessa aquest resultat: sota els costos i ingressos que hem suposat, els encerts compensen el cost de les accions, incloses les que fallen.

El gràfic també mostra que el llindar importa: un de massa baix pot fer gastar pressupost en errors, i un de massa alt pot fer perdre oportunitats.

Per tant, la simulació suggereix que el model podria ser útil per prioritzar temes, però no garanteix aquests beneficis en un mitjà real.

**Text anterior:**

Durant les 26 setmanes de prova, el mitjà petit hauria preparat 51 articles i encertat 23 vegades, amb un saldo de 1.800 euros. El gran hauria preparat 182 articles i encertat 52 vegades, amb un saldo de 13.000 euros.

*Assenyaleu els saldos i els punts de les corbes.*

Les corbes mostren com hauria canviat el saldo a la prova amb altres talls. Un tall massa baix pot consumir pressupost en errors. Un de massa alt pot fer perdre oportunitats. Els punts marquen els talls triats en validació. Els pics són observats i els imports són supòsits.

## 14. Conclusions · 6:32–7:00

El model global va anticipar sis de cada deu pics avaluables. L’esport és l’únic domini on el model local va cobrir més pics. I, a la simulació, el model va generar beneficis per als dos mitjans. Això ens dona una manera de prioritzar quins temes val la pena mirar primer quan tenim un pressupost limitat. Gràcies.
