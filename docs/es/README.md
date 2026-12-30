# Documentación del Proyecto

*[English](../README.md) · Español*

Documentación de negocio, datos, arquitectura y operación de la **MLB Performance Intelligence Platform**, en el orden en que se construyó el proyecto: del problema de negocio a la plataforma automatizada.

<p align="center"><img src="../architecture/architecture_es.png" width="860" alt="Diagrama de arquitectura"/></p>

Arquitectura: [PNG en español](../architecture/architecture_es.png) · [PNG en inglés](../architecture/architecture_en.png) · fuentes editables [`architecture_es.drawio`](../architecture/architecture_es.drawio) y [`architecture_en.drawio`](../architecture/architecture_en.drawio), que se abren en [diagrams.net](https://app.diagrams.net).

| # | Documento | Qué responde | Estado |
|---|---|---|---|
| 01 | [Requerimientos de Negocio](01_Requerimientos_de_Negocio.md) | Problema, usuarios, preguntas de negocio, alcance, requerimientos y criterios de éxito | Completo, v2.1 |
| 02 | [Catálogo de KPIs](02_Catalogo_de_KPIs.md) | Cada KPI con su fórmula, tabla Gold y columna | Completo |
| 03 | [Evaluación de Fuentes](03_Evaluacion_de_Fuentes.md) | Endpoints de la MLB Stats API, hallazgos del perfilado y las decisiones que provocaron | Completo |
| 04 | [Modelo de Datos y Arquitectura](04_Modelo_de_Datos.md) | Capas Medallion, esquema estrella, estrategia incremental y orquestación | Completo |
| 05 | [Diccionario de Datos](05_Diccionario_de_Datos.md) | Cada tabla y vista columna por columna, con su granularidad y el notebook que la construye | Completo |
| 06 | [Guía del Pipeline y los Notebooks](06_Pipeline_y_Notebooks.md) | El job de 13 tareas y qué lee, hace y escribe cada notebook | Completo |
| 07 | [Decisiones de Arquitectura](07_Decisiones_de_Arquitectura.md) | Por qué el pipeline está construido así, en 12 ADRs | Completo |
| 08 | [Calidad y Validación](08_Calidad_y_Validacion.md) | 14 controles automáticos y la conciliación con las cifras oficiales de la MLB | Completo, cifras del 28 dic 2026 |
| 09 | [Modelo de Probabilidad de Victoria](09_Modelo_Probabilidad_Victoria.md) | Variables, resultados en una temporada no vista, calibración y límites | Completo, temporada 2026 completa |
| 10 | [Manual de Operaciones](10_Manual_de_Operaciones.md) | Automatización diaria, protecciones, fechas clave y qué hacer cuando algo falla | Completo |
| 11 | [Historia del Proyecto](11_Historia_del_Proyecto.md) | De v1 a v2.3.2 y las lecciones aprendidas | Completo |
| 12 | [Guía Paso a Paso](12_Guia_Paso_a_Paso.md) | Reconstruirlo todo: prueba local → Databricks → carga histórica → automatización → web y Power BI | Completo |
| 13 | [Hoja de Ruta y Mejoras](13_Hoja_de_Ruta.md) | Pendientes con fecha, qué mejorar, qué construir y en qué orden | Documento vivo |

Relacionado: [Power BI](../../powerbi/README.es.md) · [Plataforma web](../../web/README.es.md) · [Plataforma en vivo](https://stanly06.github.io/mlb-intelligence/) · [Video de 15 minutos](https://youtu.be/9-r3s-l7B14) · [Modelo explicado línea por línea](../../src/ml/01_Win_Probability_Model_Documentado_ES.ipynb)

## Rutas de lectura sugeridas

| Si eres… | Lee |
|---|---|
| Reclutador o gerente, 5 minutos | README del repositorio → diagrama de arquitectura → 01 → 11 |
| Analista de datos | 02 → 05 → 08 |
| Ingeniero de datos | 04 → 06 → 07 → 10 → 12 |
| Alguien que quiere ejecutarlo | 12 → 10 |
| Científico de datos | 09 → 06, notebook de variables |
