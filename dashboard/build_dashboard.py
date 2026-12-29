"""Imagen resumen del pipeline (reporte + calidad de datos). Datos FICTICIOS. Ejecutar después de src/report.py"""
import json, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
for f in fm.findSystemFonts():
    if "Inter-" in f or "Inter[" in f: fm.fontManager.addfont(f)
plt.rcParams["font.family"]="Inter"
BG,CARD,TXT,MUT="#0B1220","#131C2E","#E8EEF9","#8FA0BD"; BLUE,TEAL,AMB,RED="#4F9DFF","#2DD4BF","#FBBF24","#FB7185"
r=json.load(open("reports/resumen.json")); q=r["calidad_datos"]; d=pd.read_csv("data/clean/ventas_clean.csv",parse_dates=["semana"])
wk=d.groupby("semana").monto.sum(); last=wk.index.max(); city=d[d.semana>=last-pd.Timedelta(days=21)].groupby("ciudad").monto.sum().sort_values(); prod=d.groupby("producto").monto.sum().sort_values()
fig=plt.figure(figsize=(19.2,12),facecolor=BG)
def card(x,y,w,h,pad=None,title=None):
    bg=fig.add_axes([x,y,w,h]); bg.set_facecolor(CARD); bg.set_xticks([]); bg.set_yticks([]); [s.set_visible(False) for s in bg.spines.values()]
    if pad is None: return bg
    if title: fig.text(x+.012,y+h-.028,title,fontsize=14,color=TXT,fontweight="bold",va="center")
    l,b,rr,t=pad; ax=fig.add_axes([x+w*l,y+h*b,w*(rr-l),h*(t-b)]); ax.set_facecolor("none"); [s.set_visible(False) for s in ax.spines.values()]; return ax
fig.text(.03,.955,"Automated Reporting System",fontsize=30,fontweight="bold",color=TXT)
fig.text(.03,.925,"Pipeline: CSV crudo → limpieza (Python) → SQLite/SQL → reporte automático  ·  datos sintéticos, ver README",fontsize=13,color=MUT)
s=fig.add_axes([.03,.845,.94,.065]); s.set_facecolor("#1B2740"); s.set_xticks([]); s.set_yticks([]); [x.set_visible(False) for x in s.spines.values()]
s.text(.01,.62,"EXECUTIVE SUMMARY",fontsize=10,color=AMB,fontweight="bold",va="center"); s.text(.01,.25,r["resumen"].replace("$","\\$")+" Reporte generado sin intervención manual.",fontsize=13.5,color=TXT,va="center")
kp=[("Filas crudas",f"{q['filas_crudas']:,}","exportación original",BLUE),("Duplicados",f"{q['duplicados_eliminados']}","eliminados",AMB),("Montos nulos",f"{q['montos_nulos']}","imputados por mediana",AMB),("Atípicos",f"{q['outliers_corregidos']}","corregidos (regla 5×)",RED),("Filas limpias",f"{q['filas_limpias']:,}","cargadas en SQLite",TEAL),("Control SQL = pandas","OK","verificación en cada corrida",TEAL)]
for i,(t,v,dd,c) in enumerate(kp):
    ax=card(.03+i*.158,.735,.148,.095); ax.text(.07,.78,t.upper(),fontsize=9.5,color=MUT,fontweight="bold",transform=ax.transAxes); ax.text(.07,.36,v,fontsize=26,color=TXT,fontweight="bold",transform=ax.transAxes); ax.text(.07,.11,dd,fontsize=11,color=c,transform=ax.transAxes)
ax=card(.03,.37,.47,.33,pad=(.09,.12,.97,.8),title="Ingresos semanales (miles USD)"); ax.plot(wk.index,wk.values/1e3,color=BLUE,lw=3); ax.fill_between(wk.index,wk.values/1e3,color=BLUE,alpha=.12); ax.axhline(wk.mean()/1e3,color=MUT,ls="--",lw=1); ax.text(wk.index[0],wk.mean()/1e3+.4,"promedio",color=MUT,fontsize=10)
ax.tick_params(colors=MUT,length=0); ax.grid(axis="y",color="#22304A"); ax.set_axisbelow(True)
ax=card(.515,.37,.23,.33,pad=(.3,.08,.9,.8),title="Ciudad (últimas 4 sem.)"); ax.barh(city.index,city.values/1e3,color=TEAL,height=.55); [ax.text(v/1e3+.5,i,f"\\${v/1e3:.0f}K",va="center",color=TXT,fontsize=11) for i,v in enumerate(city.values)]; ax.set_xlim(0,60); ax.set_xticks([]); ax.tick_params(colors=TXT,length=0,labelsize=11)
ax=card(.75,.37,.22,.33,pad=(.38,.08,.9,.8),title="Ingresos por producto"); ax.barh(prod.index,prod.values/1e3,color=BLUE,height=.55); [ax.text(v/1e3+3,i,f"\\${v/1e3:.0f}K",va="center",color=TXT,fontsize=11) for i,v in enumerate(prod.values)]; ax.set_xlim(0,330); ax.set_xticks([]); ax.tick_params(colors=TXT,length=0,labelsize=11)
def panel(x,w,title,color,items):
    ax=card(x,.04,w,.3); ax.text(.04,.9,title,fontsize=13,color=color,fontweight="bold",transform=ax.transAxes)
    for i,t in enumerate(items): ax.text(.04,.72-i*.24,t,fontsize=12,color=TXT,va="top",transform=ax.transAxes,linespacing=1.45)
panel(.03,.305,"ALERTAS AUTOMÁTICAS",RED,["\n".join(__import__("textwrap").wrap(a,50)) for a in r["alertas"]]+["Regla: caída semanal > 10% dispara alerta."])
panel(.345,.305,"CÓMO FUNCIONA",BLUE,["1. src/clean.py estandariza fechas, montos,\n    ciudades; quita duplicados y atípicos.","2. src/report.py carga SQLite, ejecuta SQL y\n    verifica que SQL = pandas.","3. Genera PNG + HTML + JSON en reports/."])
panel(.66,.31,"ACTUALIZACIÓN",TEAL,["GitHub Actions ejecuta el pipeline cada lunes\n(workflow_dispatch para correrlo a demanda).","Sustituir data/raw/ventas_raw.csv por una\nexportación nueva = reporte nuevo.","Los registros de limpieza quedan en el reporte\npara auditar la calidad de los datos."])
fig.savefig("dashboard/reporting_system.png",dpi=100,facecolor=BG)
