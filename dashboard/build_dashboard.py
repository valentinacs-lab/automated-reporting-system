"""Dashboard v2 (diseño ejecutivo). Datos FICTICIOS. Ejecutar desde la raíz del repo, después de src/report.py."""
import json, sys, pandas as pd, numpy as np, matplotlib.dates as md; sys.path.insert(0,"dashboard"); from style import *
r=json.load(open("reports/resumen.json")); q=r["calidad_datos"]; d=pd.read_csv("data/clean/ventas_clean.csv",parse_dates=["semana"])
wk=d.groupby("semana").monto.sum()/1e3
fig,bg=new()
header(bg,"05 · Automated Reporting System","De un CSV con errores a un reporte semanal que se genera solo",
 "Ventas ficticias de una tienda inventada · Python + SQL + GitHub Actions · datos sintéticos, ver README")
kpis(bg,[("Filas crudas",f"{q['filas_crudas']:,}".replace(",","."),"exportación original",BLUE),("Duplicados eliminados",f"{q['duplicados_eliminados']}",f"{q['duplicados_eliminados']/q['filas_crudas']*100:.0f}% de las filas",AMB),
 ("Montos atípicos corregidos",f"{q['outliers_corregidos']}","errores de captura (regla 5×)",RED),("Control SQL = pandas","OK","verificado en cada corrida",TEAL)])
ax=panel(fig,bg,60,370,1060,530,"Ingresos semanales (miles USD)","Salida del pipeline: KPI calculado con SQL sobre datos limpios")
ax.plot(wk.index,wk.values,color=BLUE,lw=3); ax.fill_between(wk.index,wk.values,color=BLUE,alpha=.10); ax.axhline(wk.mean(),color=MUT,ls="--",lw=1.2)
ax.text(wk.index[-1],wk.mean()+.6,"promedio",color=MUT,fontsize=11,ha="right"); grid(ax); ax.set_ylim(0,wk.max()*1.12); ax.xaxis.set_major_formatter(md.DateFormatter("%b")); ax.xaxis.set_major_locator(md.MonthLocator())
lo=wk.idxmin(); note(ax,(lo,wk.min()),(lo+pd.Timedelta(days=20),wk.min()*0.55),f"Mínimo: \\${wk.min():.1f}K",AMB)
ax=panel(fig,bg,1144,370,716,530,"Problemas de calidad corregidos (filas)","Sin esta limpieza, los KPIs nacen mal",pad=(190,86,70,34))
items=[("Duplicados",q["duplicados_eliminados"],AMB),("Montos vacíos",q["montos_nulos"],BLUE),("Montos atípicos",q["outliers_corregidos"],RED)]
ax.barh([i[0] for i in items][::-1],[i[1] for i in items][::-1],color=[i[2] for i in items][::-1],height=.5)
for i,(n,v,c) in enumerate(items[::-1]): ax.text(v+1.5,i,str(v),va="center",color=TXT,fontsize=15,fontweight="bold")
ax.set_xlim(0,95); ax.set_xticks([]); ax.tick_params(labelsize=13,colors=TXT)
strip(bg,"Flujo","CSV crudo  →  limpieza (Python)  →  SQLite + SQL  →  reporte PNG/HTML  →  alertas · se ejecuta cada lunes con GitHub Actions.")
footer(bg,"Datos sintéticos (src/generate_raw.py, semilla fija) con errores sembrados a propósito. Reglas de limpieza a validar con el negocio antes de usarse con datos reales.")
fig.savefig("dashboard/reporting_system.png",dpi=100,facecolor=BG)
