# 05 · Automated Reporting System

> **Datos ficticios.** Las "ventas" son sintéticas (`src/generate_raw.py`, semilla fija) e incluyen errores típicos a propósito. No corresponden a ninguna empresa real.

![Dashboard](dashboard/reporting_system.png)

## Problema de negocio
El reporte semanal se arma a mano: se descarga un CSV, se corrigen errores en Excel, se copian cifras a una presentación. Es lento, depende de una persona y es difícil de auditar. **Objetivo:** un pipeline que limpie los datos, calcule los KPIs con SQL y genere el reporte solo.

## Datos
`data/raw/ventas_raw.csv`: 3.924 filas con duplicados, fechas en dos formatos, montos como texto con símbolos, ciudades escritas de varias formas, nulos y errores de digitación.

## Arquitectura
```
data/raw/*.csv ─► src/clean.py ─► data/clean (CSV + SQLite) ─► sql/kpis.sql ─► src/report.py ─► reports/ (PNG, HTML, JSON)
                     (Python)                                      (SQL)            └─ alertas + registro de calidad de datos
```
- **Limpieza (`src/clean.py`):** elimina duplicados, unifica fechas y ciudades, convierte montos, imputa nulos por mediana de producto y corrige atípicos (> 5× lo esperado).
- **SQL (`sql/kpis.sql`):** ventas por semana, por ciudad y por producto sobre SQLite.
- **Control:** cada corrida verifica que el total en SQL coincida con pandas.
- **Alertas:** caída semanal > 10% y registro de problemas de calidad corregidos.
- **Actualización automática:** `.github/workflows/weekly_report.yml` ejecuta el pipeline cada lunes (o a demanda) y publica el reporte como artefacto.

## Resultado
Del CSV crudo salen 3.847 filas limpias (77 duplicados, 39 nulos imputados, 21 atípicos corregidos) y un reporte semanal (`reports/reporte_semanal.html`) en segundos, con el registro de calidad de datos incluido para auditar.

## Reproducir
```bash
pip install -r requirements.txt
python src/generate_raw.py 26     # crea datos crudos de ejemplo
python src/report.py              # limpia, carga SQLite, calcula KPIs y genera reports/
python dashboard/build_dashboard.py
```
Para usar datos propios, reemplaza `data/raw/ventas_raw.csv` (mismas columnas) y ajusta las reglas de `src/clean.py`.

## Limitaciones
Las reglas de imputación y atípicos son sencillas y deben validarse con el negocio antes de usarse con datos reales. En producción convendría una base de datos central y notificación por correo o chat.
