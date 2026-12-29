"""Genera exportaciones 'sucias' FICTICIAS (ventas semanales de una tienda inventada) para probar el pipeline.
Problemas incluidos a propósito: duplicados, fechas en formatos mixtos, montos como texto con símbolos, nulos, ciudades con distinta escritura, outliers."""
import numpy as np, pandas as pd, sys
rng=np.random.default_rng(5); weeks=int(sys.argv[1]) if len(sys.argv)>1 else 26
start=pd.Timestamp("2025-07-07"); rows=[]; cities={"Bogotá":["Bogotá","bogota","BOGOTA "],"Medellín":["Medellín","medellin"],"Cali":["Cali","cali "]}
prods={"Plan Básico":40,"Plan Pro":95,"Plan Empresa":240,"Add-on Soporte":25}
n=0
for w in range(weeks):
    for _ in range(int(rng.integers(120,170))):
        n+=1; d=start+pd.Timedelta(days=int(w*7+rng.integers(0,7)))
        city=rng.choice(list(cities),p=[.5,.3,.2]); p=rng.choice(list(prods),p=[.4,.3,.1,.2]); q=int(rng.integers(1,4))
        amt=prods[p]*q*(1+rng.normal(0,.04)); 
        if rng.random()<.004: amt*=25  # outlier de digitación
        fmt=rng.choice(["%Y-%m-%d","%d/%m/%Y"],p=[.7,.3])
        rows.append((f"V{n:06d}",d.strftime(fmt),rng.choice(cities[city]),p,q,(f"${amt:,.2f}" if rng.random()<.5 else f"{amt:.2f}"),rng.choice(["web","tienda","whatsapp",None],p=[.4,.3,.25,.05])))
df=pd.DataFrame(rows,columns=["id_venta","fecha","ciudad","producto","cantidad","monto","canal"])
df=pd.concat([df,df.sample(frac=.02,random_state=1)]); df.loc[df.sample(frac=.01,random_state=2).index,"monto"]=None
df.sample(frac=1,random_state=3).to_csv("data/raw/ventas_raw.csv",index=False); print(len(df),"filas crudas,",weeks,"semanas")
