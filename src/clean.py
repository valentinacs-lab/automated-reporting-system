"""Limpieza: estandariza tipos, elimina duplicados, normaliza ciudades, trata nulos y outliers. Devuelve (df_limpio, log)."""
import pandas as pd, numpy as np
def clean(raw):
    log={"filas_crudas":len(raw)}; df=raw.copy()
    df=df.drop_duplicates(subset="id_venta"); log["duplicados_eliminados"]=log["filas_crudas"]-len(df)
    f=pd.to_datetime(df.fecha,format="%Y-%m-%d",errors="coerce"); f2=pd.to_datetime(df.fecha,format="%d/%m/%Y",errors="coerce"); df["fecha"]=f.fillna(f2)
    log["fechas_invalidas"]=int(df.fecha.isna().sum()); df=df.dropna(subset=["fecha"])
    df["monto"]=pd.to_numeric(df.monto.astype(str).str.replace(r"[$,]","",regex=True),errors="coerce")
    m={"bogota":"Bogotá","medellin":"Medellín","cali":"Cali"}
    df["ciudad"]=df.ciudad.str.strip().str.lower().str.normalize("NFKD").str.encode("ascii","ignore").str.decode("ascii").map(m)
    df["canal"]=df.canal.fillna("sin dato")
    log["montos_nulos"]=int(df.monto.isna().sum())
    med=df.groupby("producto").monto.transform("median"); df["monto"]=df.monto.fillna(med*df.cantidad/df.groupby("producto").cantidad.transform("median"))
    ref=df.groupby("producto").monto.transform("median")/df.groupby("producto").cantidad.transform("median")*df.cantidad
    out=df.monto>5*ref; log["outliers_corregidos"]=int(out.sum()); df.loc[out,"monto"]=ref[out]
    df["semana"]=df.fecha.dt.to_period("W-SUN").dt.start_time
    log["filas_limpias"]=len(df); return df,log
