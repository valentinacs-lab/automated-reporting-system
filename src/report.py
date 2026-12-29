"""Pipeline completo: lee data/raw -> limpia -> carga en SQLite -> calcula KPIs con SQL -> genera reporte (PNG + HTML + Markdown) en reports/.
Uso: python src/report.py"""
import pandas as pd, sqlite3, json, datetime as dt, matplotlib, sys, os
matplotlib.use("Agg"); import matplotlib.pyplot as plt
sys.path.insert(0,os.path.dirname(__file__)); from clean import clean
raw=pd.read_csv("data/raw/ventas_raw.csv",dtype=str); raw["cantidad"]=raw.cantidad.astype(int)
df,log=clean(raw); os.makedirs("data/clean",exist_ok=True); df.to_csv("data/clean/ventas_clean.csv",index=False)
con=sqlite3.connect("data/clean/ventas.db"); d2=df.copy(); d2["fecha"]=d2.fecha.dt.strftime("%Y-%m-%d"); d2["semana"]=d2.semana.dt.strftime("%Y-%m-%d"); d2.to_sql("ventas",con,if_exists="replace",index=False)
wk=pd.read_sql("SELECT semana, SUM(monto) ingresos, COUNT(*) tx FROM ventas GROUP BY semana ORDER BY semana",con,parse_dates=["semana"])
city=pd.read_sql("SELECT ciudad, SUM(monto) ingresos FROM ventas WHERE semana >= (SELECT DATE(MAX(semana),'-21 day') FROM ventas) GROUP BY ciudad ORDER BY ingresos DESC",con)
prod=pd.read_sql("SELECT producto, SUM(monto) ingresos FROM ventas GROUP BY producto ORDER BY ingresos DESC",con)
assert abs(wk.ingresos.sum()-df.monto.sum())<1e-6   # control: SQL == pandas
last,prev=wk.iloc[-1],wk.iloc[-2]; chg=last.ingresos/prev.ingresos-1   # última semana (completa en estos datos) vs anterior
alerts=[]
if chg<-0.1: alerts.append(f"Ingresos de la semana {last.semana:%d-%b} cayeron {chg*100:.1f}% vs la semana anterior.")
if log["outliers_corregidos"]>0: alerts.append(f"{log['outliers_corregidos']} montos atípicos corregidos (posible error de captura).")
if log["duplicados_eliminados"]>0: alerts.append(f"{log['duplicados_eliminados']} registros duplicados eliminados.")
top=prod.iloc[0]
summary=f"Semana {last.semana:%d-%b-%Y}: ingresos ${last.ingresos:,.0f} ({chg*100:+.1f}% vs semana anterior). Producto líder: {top['producto']} ({top.ingresos/prod.ingresos.sum()*100:.0f}% de ingresos)."
os.makedirs("reports",exist_ok=True)
fig,ax=plt.subplots(1,2,figsize=(14,4.8)); ax[0].plot(wk.semana,wk.ingresos/1e3,color="#4F9DFF",lw=2.5); ax[0].set_title("Ingresos semanales (miles $)"); ax[0].grid(alpha=.25)
ax[1].barh(city.ciudad[::-1],city.ingresos[::-1]/1e3,color="#2DD4BF"); ax[1].set_title("Ingresos por ciudad, últimas 4 semanas (miles $)")
for a in ax: [s.set_visible(False) for s in a.spines.values()]
plt.tight_layout(); plt.savefig("reports/reporte_semanal.png",dpi=110); 
html=f"<html><meta charset='utf-8'><body style='font-family:Inter,Arial;max-width:900px;margin:30px auto'><h1>Reporte semanal automatizado</h1><p><b>{summary}</b></p><img src='reporte_semanal.png' width='100%'><h3>Alertas</h3><ul>{''.join(f'<li>{a}</li>' for a in alerts)}</ul><h3>Calidad de datos</h3><pre>{json.dumps(log,indent=1)}</pre><p style='color:#888'>Generado {dt.datetime.now():%Y-%m-%d %H:%M}. Datos ficticios.</p></body></html>"
open("reports/reporte_semanal.html","w",encoding="utf-8").write(html)
json.dump({"resumen":summary,"alertas":alerts,"calidad_datos":log},open("reports/resumen.json","w"),ensure_ascii=False,indent=1)
print(summary); print(log); print(alerts)
