-- Tabla: ventas (data/clean). Ejecutada por src/report.py sobre SQLite.
-- Ventas por semana
SELECT semana, ROUND(SUM(monto),2) AS ingresos, COUNT(*) AS transacciones FROM ventas GROUP BY semana ORDER BY semana;
-- Ingresos por ciudad en las últimas 4 semanas
SELECT ciudad, ROUND(SUM(monto),2) AS ingresos FROM ventas WHERE semana >= (SELECT DATE(MAX(semana),'-21 day') FROM ventas) GROUP BY ciudad ORDER BY ingresos DESC;
-- Ingresos por producto
SELECT producto, ROUND(SUM(monto),2) AS ingresos, SUM(cantidad) AS unidades FROM ventas GROUP BY producto ORDER BY ingresos DESC;
