# Generates docs/architecture/architecture_{es,en}.drawio (open in diagrams.net; PNGs exported from the drawio viewer).
# Usage: python scripts/generate_architecture_diagram.py docs/architecture
import html,sys
def esc(s): return html.escape(s,quote=True)
IC={'cal':'https://icons.diagrams.net/assets/material-symbols/1/Calendar_Month.svg','ball':'https://icons.diagrams.net/assets/material-symbols/1/Sports_Baseball.svg',
'person':'https://icons.diagrams.net/assets/material-symbols/1/Person.svg','groups':'https://icons.diagrams.net/assets/material-symbols/1/Groups.svg',
'stadium':'https://icons.diagrams.net/assets/material-symbols/1/Stadium.svg','trophy':'https://icons.diagrams.net/assets/material-symbols/1/Trophy.svg',
'python':'https://icons.diagrams.net/assets/carbon-icons/1/Logo_Python.svg','json':'https://icons.diagrams.net/assets/files/1/JSON-35.svg',
'lake':'https://app.diagrams.net/img/lib/mscae/Data_Lake.svg','dbx':'https://app.diagrams.net/img/lib/azure2/analytics/Azure_Databricks.svg',
'sql':'https://app.diagrams.net/img/lib/mscae/SQL_DataWarehouse.svg','gha':'https://icons.diagrams.net/assets/digitalocean/1/Developer_Tools_-_GitHub_Actions.png',
'pbi':'https://app.diagrams.net/img/lib/azure2/power_platform/PowerBI.svg','model':'https://icons.diagrams.net/assets/material-symbols/1/Model_Training.svg',
'mlb':'https://www.mlbstatic.com/team-logos/league-on-light/1.svg','mail':'https://icons.diagrams.net/icon-cache1/UI_Essential-2006/UI_Essential_Outline_1_essential-app-ui-email-notification-alert-697.svg'}
T={
'es':dict(sub='Arquitectura de datos end-to-end · MLB Stats API → Databricks Lakehouse → modelo de predicción → web y Power BI',
 A='1 · FUENTE OFICIAL',B='2 · INGESTA AUTOMÁTICA',C='3 · DATABRICKS LAKEHOUSE',D='4 · PUBLICACIÓN Y CONSUMO',
 src=[('cal','Calendario','/schedule','juegos, marcador y<br>abridores probables'),('ball','Boxscore','/game/{pk}/boxscore','bateo y pitcheo<br>de cada jugador'),
      ('person','Jugadores','/people','país de nacimiento,<br>posición y perfil'),('groups','Equipos','/teams','ligas y divisiones'),
      ('stadium','Estadios','/venues','ciudad y ubicación'),('trophy','Posiciones','/standings','récord oficial<br>para conciliar')],
 srcnote='<b>statsapi.mlb.com</b><br>API REST pública · <b>GET</b><br><font style="font-size:13px" color="#5A626E">JSON · 2024–2026 · temporada regular y postemporada</font>',
 steps=[('api','Extracción incremental','ayer + 3 días · backfill por temporada'),('python','Cliente Python','reintentos · peticiones en paralelo'),
        ('json','Sobre JSON por respuesta','URL · estado HTTP · fecha'),('#','Evita duplicados','huella SHA-256 del contenido'),
        ('lake','Archivo crudo inmutable','Volume bronze.mlb_api_raw')],
 warn='<b>API caída</b> → reintentos<br><font style="font-size:13px">el Job falla sin publicar y la web conserva los últimos datos</font>',
 dbx='<b>Databricks</b><br>Serverless · Free Edition',uc='<b>Unity Catalog</b><br>catálogo mlb_intelligence',
 al='<b>Auto Loader</b> · ingesta incremental (cada archivo una sola vez)',
 br='<b>BRONZE</b><br><font style="font-size:13px">respuestas crudas<br>payload + SHA<br>trazabilidad</font>',
 si='<b>SILVER</b><br><font style="font-size:13px">juegos · boxscores<br>dimensiones<br>MERGE incremental</font>',
 go='<b>GOLD</b><br><font style="font-size:13px">KPIs de equipos,<br>jugadores y países<br>modelo estrella</font>',
 areas='Áreas de análisis',chips=['LIGA','EQUIPO','JUGADOR','H2H','PAÍSES','CALENDARIO'],
 ml='<b>Modelo de probabilidad de victoria</b><br><font style="font-size:13px">variables sin fuga de datos · regresión logística · 56 % de acierto vs 52.9 % del local</font>',
 dq='<b>Control de calidad · 14 reglas</b><br><font style="font-size:13px">récord y carreras conciliados 90/90 con las posiciones oficiales<br>un fallo crítico detiene la exportación</font>',
 note='Código versionado en GitHub y sincronizado con un Git folder de Databricks:<br>el Job siempre corre la versión publicada',
 outs=[('json','Exportación JSON','tarea 13 del Job'),('gha','GitHub Actions','valida frescura y calidad, y publica'),
       ('web','Plataforma web ES / EN','9 páginas · Chart.js · GitHub Pages'),('pbi','Power BI','modelo estrella (modo Import)')],
 users='<b>Usuarios</b><br>reclutadores, analistas y aficionados<br>abren la plataforma desde el portafolio',
 lab_json='JSON',lab_new='archivos nuevos',lab_kpi='KPIs',lab_imp='Import',
 band='<b>Lakeflow Jobs · orquestación diaria</b><br><font style="font-size:16px">13 tareas · extracción → Bronze → Silver → Gold → modelo → calidad → exportación · 06:07 hora RD (lunes en temporada baja) · reintentos automáticos</font>',
 mail='Correo de alerta<br>si algo falla',
 disc='Proyecto personal de portafolio con datos públicos de la MLB Stats API. Logo MLB © MLB, solo para identificar la fuente. No afiliado a MLB.'),
'en':dict(sub='End-to-end data architecture · MLB Stats API → Databricks Lakehouse → prediction model → web and Power BI',
 A='1 · OFFICIAL SOURCE',B='2 · AUTOMATED INGESTION',C='3 · DATABRICKS LAKEHOUSE',D='4 · PUBLISHING & CONSUMPTION',
 src=[('cal','Schedule','/schedule','games, scores and<br>probable starters'),('ball','Box score','/game/{pk}/boxscore','batting and pitching<br>for every player'),
      ('person','Players','/people','birth country,<br>position and profile'),('groups','Teams','/teams','leagues and divisions'),
      ('stadium','Venues','/venues','city and location'),('trophy','Standings','/standings','official records<br>to reconcile')],
 srcnote='<b>statsapi.mlb.com</b><br>public REST API · <b>GET</b><br><font style="font-size:13px" color="#5A626E">JSON · 2024–2026 · regular season and postseason</font>',
 steps=[('api','Incremental extraction','yesterday + 3 days · season backfill'),('python','Python client','retries · parallel requests'),
        ('json','JSON envelope per response','URL · HTTP status · timestamp'),('#','No duplicates','SHA-256 of the payload'),
        ('lake','Immutable raw file','Volume bronze.mlb_api_raw')],
 warn='<b>API down</b> → retries<br><font style="font-size:13px">the Job fails without publishing and the site keeps the last good data</font>',
 dbx='<b>Databricks</b><br>Serverless · Free Edition',uc='<b>Unity Catalog</b><br>catalog mlb_intelligence',
 al='<b>Auto Loader</b> · incremental ingestion (each file exactly once)',
 br='<b>BRONZE</b><br><font style="font-size:13px">raw responses<br>payload + SHA<br>lineage</font>',
 si='<b>SILVER</b><br><font style="font-size:13px">games · box scores<br>dimensions<br>incremental MERGE</font>',
 go='<b>GOLD</b><br><font style="font-size:13px">team, player and<br>country KPIs<br>star schema</font>',
 areas='Analysis areas',chips=['LEAGUE','TEAM','PLAYER','H2H','COUNTRY','SCHEDULE'],
 ml='<b>Win-probability model</b><br><font style="font-size:13px">leak-free features · logistic regression · 56% accuracy vs 52.9% home baseline</font>',
 dq='<b>Data quality · 14 checks</b><br><font style="font-size:13px">records and runs reconciled 90/90 with official standings<br>a critical failure stops the export</font>',
 note='Code versioned in GitHub and synced to a Databricks Git folder:<br>the Job always runs the published version',
 outs=[('json','JSON export','Job task 13'),('gha','GitHub Actions','checks freshness and quality, then publishes'),
       ('web','Web platform ES / EN','9 pages · Chart.js · GitHub Pages'),('pbi','Power BI','star schema (Import mode)')],
 users='<b>Users</b><br>recruiters, analysts and fans<br>open the platform from the portfolio',
 lab_json='JSON',lab_new='new files',lab_kpi='KPIs',lab_imp='Import',
 band='<b>Lakeflow Jobs · daily orchestration</b><br><font style="font-size:16px">13 tasks · extract → Bronze → Silver → Gold → model → quality → export · 06:07 Santo Domingo time (Mondays in the off-season) · automatic retries</font>',
 mail='Alert e-mail<br>if anything fails',
 disc='Personal portfolio project with public data from the MLB Stats API. MLB logo © MLB, shown only to identify the data source. Not affiliated with MLB.')}
def build(lang):
  t=T[lang];C=[];n=[0]
  def cell(id,val,style,parent='1',x=0,y=0,w=0,h=0):
    C.append(f'<mxCell id="{id}" value="{esc(val)}" style="{style}" vertex="1" parent="{parent}"><mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')
  def edge(id,s,tg,style,val='',parent='1',pts=None):
    g='<mxGeometry relative="1" as="geometry"/>' if not pts else '<mxGeometry relative="1" as="geometry"><Array as="points">'+''.join(f'<mxPoint x="{a}" y="{b}"/>' for a,b in pts)+'</Array></mxGeometry>'
    C.append(f'<mxCell id="{id}" value="{esc(val)}" style="{style}" edge="1" parent="{parent}" source="{s}" target="{tg}">{g}</mxCell>')
  img=lambda k:f'shape=image;html=1;imageAspect=0;aspect=fixed;image={IC[k]};'
  E='edgeStyle=orthogonalEdgeStyle;rounded=1;html=1;strokeColor=#5A626E;strokeWidth=2;endArrow=block;endFill=1;'
  X='edgeStyle=orthogonalEdgeStyle;rounded=1;html=1;strokeColor=#334155;strokeWidth=3;endArrow=block;endFill=1;fontSize=13;'
  cell('title','MLB Performance Intelligence Platform','text;html=1;fontSize=28;fontStyle=1;align=left;fontColor=#0F172A;',x=40,y=10,w=900,h=40)
  cell('sub',t['sub'],'text;html=1;fontSize=16;align=left;fontColor=#5A626E;',x=40,y=48,w=1300,h=28)
  lane=lambda id,lab,x,w,fill,stroke,fc:cell(id,lab,f'swimlane;startSize=40;html=1;rounded=1;arcSize=4;fillColor={fill};strokeColor={stroke};fontStyle=1;fontSize=17;fontColor={fc};swimlaneFillColor={fill};',x=x,y=95,w=w,h=760)
  lane('A',t['A'],40,360,'#EEF4FF','#9DB8F2','#1D4ED8');lane('B',t['B'],460,320,'#FFF8EC','#E8C36A','#B45309')
  lane('C',t['C'],840,520,'#F5F0FF','#B9A6F0','#6D28D9');lane('D',t['D'],1420,320,'#EEFAF2','#8BCB9F','#15803D')
  for i,(ic,name,ep,desc) in enumerate(t['src']):
    y=55+i*100
    cell(f'Ac{i}','','rounded=1;arcSize=12;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#D5DAE1;fontSize=15;','A',14,y,332,88)
    cell(f'Ai{i}','',img(ic),'A',30,y+18,52,52)
    cell(f'At{i}',f'<b>{name}</b> <font face="Courier New" style="font-size:12px" color="#1D4ED8">{ep}</font><br>{desc}','text;html=1;whiteSpace=wrap;align=left;verticalAlign=middle;fontSize=14;fontColor=#1B1F24;','A',100,y+6,240,76)
    cell(f'Ag{i}','GET','rounded=1;arcSize=40;whiteSpace=wrap;html=1;fillColor=#1D4ED8;strokeColor=none;fontColor=#FFFFFF;fontSize=11;fontStyle=1;fontFamily=Courier New;','A',294,y+62,44,20)
  cell('An','','rounded=1;arcSize=12;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#9DB8F2;fontSize=14;dashed=1;','A',14,660,332,84)
  cell('Alogo','',f'image;html=1;imageAspect=0;image={IC["mlb"]};','A',26,681,80,43)
  cell('Ant',t['srcnote'],'text;html=1;whiteSpace=wrap;align=left;verticalAlign=middle;fontSize=14;fontColor=#1B1F24;','A',116,664,226,76)
  for i,(ic,name,desc) in enumerate(t['steps']):
    y=58+i*118
    if ic=='api': cell(f'Bi{i}','','aspect=fixed;html=1;dashed=0;fillColor=#2875E2;strokeColor=#ffffff;shape=mxgraph.kubernetes.icon2;prIcon=api;','B',22,y+8,52,50)
    elif ic=='#': cell(f'Bi{i}','#','rounded=1;arcSize=12;whiteSpace=wrap;html=1;fillColor=#FDE68A;strokeColor=#CA8A04;fontSize=26;fontStyle=1;','B',20,y+9,56,56)
    else: cell(f'Bi{i}','',img(ic) if ic!='lake' else f'image;aspect=fixed;html=1;image={IC["lake"]};','B',22,y+8,52,56)
    cell(f'Bs{i}',f'<b>{name}</b><br><font style="font-size:13px" color="#5A626E">{desc}</font>','rounded=1;arcSize=12;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#E8C36A;fontSize=15;','B',90,y,212,74)
    if i: edge(f'Be{i}',f'Bs{i-1}',f'Bs{i}',E,parent='B')
  cell('Bw',t['warn'],'rounded=1;arcSize=12;whiteSpace=wrap;html=1;fillColor=#FDECEC;strokeColor=#EBA3A3;fontSize=14;','B',20,660,282,84)
  cell('Cdbx','',f'image;aspect=fixed;html=1;image={IC["dbx"]};','C',24,52,52,56)
  cell('Cdt',t['dbx'],'text;html=1;align=left;verticalAlign=middle;fontSize=14;fontColor=#1B1F24;','C',84,56,190,48)
  cell('Clake','',f'image;aspect=fixed;html=1;image={IC["lake"]};','C',290,52,44,58)
  cell('Clt',t['uc'],'text;html=1;align=left;verticalAlign=middle;fontSize=14;fontColor=#1B1F24;','C',342,56,170,48)
  cell('Cal',t['al'],'rounded=1;arcSize=12;whiteSpace=wrap;html=1;fillColor=#EDE7FE;strokeColor=#8B5CF6;fontSize=15;','C',20,125,480,46)
  for id,v,f,s,x in [('Cb',t['br'],'#F6D5B8','#B5651D',20),('Cs',t['si'],'#E5E7EB','#6B7280',187),('Cg',t['go'],'#FDE68A','#CA8A04',354)]:
    cell(id,v,f'rounded=1;arcSize=12;whiteSpace=wrap;html=1;fillColor={f};strokeColor={s};fontSize=17;','C',x,198,146,118)
  edge('Ce1','Cal','Cb',E+'exitX=0.152;exitY=1;entryX=0.5;entryY=0;',parent='C');edge('Ce2','Cb','Cs',E,parent='C');edge('Ce3','Cs','Cg',E,parent='C')
  cell('Ckt',t['areas'],'text;html=1;whiteSpace=wrap;align=left;verticalAlign=middle;fontSize=14;fontColor=#5A626E;','C',20,326,300,24)
  for i,c in enumerate(t['chips']):
    cell(f'Ck{i}',f'<b>{c}</b>','rounded=1;arcSize=12;whiteSpace=wrap;html=1;fillColor=#FFF6D6;strokeColor=#CA8A04;fontSize=12;','C',20+i*81,354,74,32)
  cell('Cmi','',img('model'),'C',24,412,44,44)
  cell('Cml',t['ml'],'rounded=1;arcSize=12;whiteSpace=wrap;html=1;fillColor=#E0E7FF;strokeColor=#6366F1;fontSize=14;align=left;spacingLeft=56;','C',20,404,480,62)
  cell('Cq',t['dq'],'rounded=1;arcSize=12;whiteSpace=wrap;html=1;fillColor=#E7F6EC;strokeColor=#8BCB9F;fontSize=14;','C',20,480,480,78)
  for id,st,x,w,h,lab,lx in [('Cpy',img('python'),30,44,44,'PySpark',84),('Csql',f'image;aspect=fixed;html=1;image={IC["sql"]};',190,46,44,'SQL',246),('Cgh','dashed=0;outlineConnect=0;html=1;shape=mxgraph.webicons.github;gradientColor=#DFDEDE;',320,48,48,'GitHub',378)]:
    cell(id,'',st,'C',x,574,w,h);cell(id+'t',lab,'text;html=1;align=left;verticalAlign=middle;fontSize=15;fontColor=#1B1F24;','C',lx,580,100,32)
  cell('Cn',t['note'],'rounded=1;arcSize=12;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#D5DAE1;fontSize=14;','C',20,640,480,100)
  ys=[58,176,294,430]
  for i,((ic,name,desc),y) in enumerate(zip(t['outs'],ys)):
    if ic=='web': cell(f'Di{i}','','html=1;strokeColor=none;fillColor=#00BEF2;shape=mxgraph.azure.azure_website;','D',22,y+12,52,52)
    elif ic=='pbi': cell(f'Di{i}','',f'image;aspect=fixed;html=1;image={IC["pbi"]};','D',26,y+6,46,62)
    else: cell(f'Di{i}','',img(ic),'D',22,y+8,52,56)
    cell(f'Ds{i}',f'<b>{name}</b><br><font style="font-size:13px" color="#5A626E">{desc}</font>','rounded=1;arcSize=12;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor='+('#E8C36A' if ic=='pbi' else '#8BCB9F')+';fontSize=15;','D',90,y,212,78)
  edge('De1','Ds0','Ds1',E,parent='D');edge('De2','Ds1','Ds2',E,parent='D')
  cell('Du',t['users'],'rounded=1;arcSize=12;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#D5DAE1;fontSize=14;','D',20,570,282,92)
  edge('De3','Ds2','Du',E+'exitX=1;exitY=0.5;entryX=1;entryY=0.5;',parent='D')
  edge('X1','A','Bs0',X+'exitX=1;exitY=0.066;entryX=0.5;entryY=0;',t['lab_json'],pts=[(656,145)])
  edge('X2','Bs4','Cal',X+'exitX=1;exitY=0.5;entryX=0;entryY=0.5;',t['lab_new'],pts=[(811,662),(811,243)])
  edge('X3','Cg','Ds0',X+'exitX=1;exitY=0.5;entryX=0.5;entryY=0;',t['lab_kpi'],pts=[(1390,352),(1390,145),(1616,145)])
  edge('X4','Cg','Ds3',X.replace('strokeWidth=3','strokeWidth=2;dashed=1')+'exitX=1;exitY=0.75;entryX=0.5;entryY=1;',t['lab_imp'],pts=[(1400,381),(1400,620),(1616,620)])
  cell('O','','rounded=1;arcSize=10;html=1;fillColor=#F3EEFF;strokeColor=#8B5CF6;strokeWidth=2;',x=40,y=885,w=1700,h=96)
  cell('Oc','','html=1;strokeColor=none;fillColor=#7C3AED;shape=mxgraph.azure.scheduler_2;',x=64,y=906,w=44,h=54)
  cell('Ot',t['band'],'text;html=1;whiteSpace=wrap;align=left;verticalAlign=middle;fontSize=19;fontColor=#4C1D95;',x=126,y=896,w=1180,h=76)
  cell('Om','',img('mail'),x=1330,y=909,w=48,h=48)
  cell('Omt',t['mail'],'text;html=1;align=left;verticalAlign=middle;fontSize=15;fontColor=#991B1B;',x=1390,y=903,w=200,h=60)
  cell('ft','stanly06.github.io/mlb-intelligence  ·  github.com/Stanly06/MLB-Daily-Games-ETL-Pipeline','text;html=1;align=left;fontSize=16;fontStyle=1;fontColor=#1D4ED8;',x=40,y=995,w=1000,h=26)
  cell('fd',t['disc'],'text;html=1;align=right;fontSize=13;fontColor=#5A626E;',x=840,y=995,w=900,h=26)
  name='Arquitectura' if lang=='es' else 'Architecture'
  return f'<mxfile host="Claude"><diagram name="{name}" id="mlb"><mxGraphModel adaptiveColors="auto"><root><mxCell id="0"/><mxCell id="1" parent="0"/>'+''.join(C)+'</root></mxGraphModel></diagram></mxfile>'
out=sys.argv[1]
for lang in ('es','en'):
  open(f'{out}/architecture_{lang}.drawio','w',encoding='utf-8').write(build(lang))
print('ok')
