# Guion breve de presentacion

## 1. Objetivo
- Construir una solucion end-to-end: ETL + API + Frontend.
- Demostrar calidad de codigo, diseño y trazabilidad de datos.

## 2. Arquitectura
- Fuente: SWAPI
- ETL: Python
- Base de datos: SQLite
- API: FastAPI + Swagger
- Frontend: dashboard con Chart.js

## 3. Demo (5-7 min)
1. Correr ETL y mostrar registros cargados.
2. Abrir Swagger y probar endpoints clave.
3. Abrir dashboard y mostrar KPIs/graficas/filtros.
4. Mostrar mejora extra: `top-by-films` y filtro de altura.

## 4. Retos y soluciones
- Datos incompletos (`unknown`): normalizacion a `NULL`.
- Respuesta variable de SWAPI: soporte de lista y paginacion.
- Consistencia entre capas ETL -> API -> UI.

## 5. Cierre
- Lo construido cumple requerimientos.
- Se presentan mejoras futuras para escalar a entorno productivo.
