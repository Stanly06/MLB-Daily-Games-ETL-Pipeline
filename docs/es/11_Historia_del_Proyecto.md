# Historia del Proyecto y Registro de Cambios

## MLB Performance Intelligence Platform

Cómo el proyecto pasó de un ejercicio de ETL diario a una plataforma analítica, y el razonamiento detrás de cada paso.

---

## v1. MLB Daily Games ETL, versión inicial

Un job de Databricks que traía los juegos del día anterior desde la MLB Stats API, guardaba el JSON crudo en Bronze, construía una tabla Silver de juegos y KPIs diarios en Gold con `MERGE` de Delta. Los notebooks se conservan en [`legacy/v1/`](../../legacy/v1/).

**Límites encontrados en v1:** un solo endpoint, el calendario; sin estadísticas de jugadores ni de equipos; el código de registro copiado en tres notebooks; sin controles de calidad; sin requerimientos documentados y sin nadie que consumiera los datos.

## v2. Primero los requerimientos, octubre de 2026

1. **Requerimientos de negocio:** quién usaría datos de la MLB y qué preguntas haría ([01](01_Requerimientos_de_Negocio.md)), convertidos en un catálogo de KPIs con fórmula y columna de destino para cada número ([02](02_Catalogo_de_KPIs.md)).
2. **Evaluación de la fuente:** cada endpoint perfilado antes de modelar: forma del contenido, llaves, tipos de juego, juegos pospuestos y reanudados, jugadores con los dos equipos y códigos de país ([03](03_Evaluacion_de_Fuentes.md)).
3. **Modelo y arquitectura:** capas Medallion, esquema estrella y estrategia incremental ([04](04_Modelo_de_Datos.md), [07](07_Decisiones_de_Arquitectura.md)).
4. **Construcción:** 16 notebooks y una librería compartida, con un arnés local para probar de punta a punta sin el workspace.
5. **Carga y conciliación:** carga histórica 2024–2026, 14 controles de calidad, y victorias, derrotas y carreras de los equipos conciliadas 90 / 90 con las posiciones oficiales ([08](08_Calidad_y_Validacion.md)).
6. **Consumo:** plataforma web bilingüe con liga, equipo, jugador, enfrentamientos, líderes y países, y los recursos de Power BI.

## v2.1. Pronósticos y calendario

Variables previas al juego con joins con corte en el tiempo, modelo de probabilidad de victoria con 56 % de precisión contra 52.9 % de la línea base en una temporada no vista ([09](09_Modelo_Probabilidad_Victoria.md)), abridores probables y el calendario completo de la temporada con la elección del modelo.

## v2.2. Automatización

Job de Databricks desplegado desde el repositorio; GitHub Actions sincroniza el job cada mañana y publica la página después de cada ejecución ([10](10_Manual_de_Operaciones.md)). Correcciones encontradas en producción: conversiones en modo ANSI en serverless y la detección del Git folder en el script de despliegue.

## v2.3. Vista ejecutiva de la liga

Primero una auditoría: qué métricas podía soportar Gold y cuáles necesitaban datos nuevos. Resultado: las tasas de la liga se podían derivar, pero los rankings de equipos no se podían construir desde las tablas de temporada por jugador por los jugadores cambiados. Se crearon tablas de exportación nuevas desde la granularidad de juego, validadas contra las estadísticas oficiales de equipo de la MLB, con el bateo igual en 90 / 90, y luego la página Liga: KPIs contra la temporada anterior, tendencias mensuales y rankings de ofensiva y pitcheo por equipo.

## v2.3.1. Operar en Free Edition, noviembre de 2026

La cuota de uso de Databricks Free Edition detuvo ejecuciones con `RESOURCE_EXHAUSTED` y deshabilitó por un tiempo las ejecuciones nuevas. El script de despliegue ahora trata esos límites como advertencias, el job corre una vez por semana en temporada baja y el workflow de actualización hace cinco intentos al día y acepta datos de hasta 8 días ([10](10_Manual_de_Operaciones.md)).

## Actualización de la documentación, noviembre de 2026

Arquitectura editable en draw.io en español e inglés ([`architecture/`](../architecture/)), guía de construcción paso a paso ([12](12_Guia_Paso_a_Paso.md)), BRD 2.0 con trazabilidad de requerimientos ([01](01_Requerimientos_de_Negocio.md)) y una hoja de ruta priorizada ([13](13_Hoja_de_Ruta.md)).

## v2.3.2. Cierre de la temporada 2026 y presentación, diciembre de 2026

- **Temporada 2026 completa:** el último juego de la Serie Mundial fue el 28 de octubre; la ejecución del 28 de diciembre cerró con 7,418 juegos completados y 14 de 14 controles aprobados ([08](08_Calidad_y_Validacion.md)). El modelo, evaluado con la temporada completa, quedó en 56.1 % ([09](09_Modelo_Probabilidad_Victoria.md)).
- **Plataforma web:** fotos oficiales de ESPN cuando el servidor de fotos de la MLB devuelve una imagen genérica, con iniciales si no hay coincidencia, y medición de visitas con Google Analytics.
- **Video:** recorrido de 15 minutos en español con capítulos, de los requerimientos a la plataforma web: [youtu.be/9-r3s-l7B14](https://youtu.be/9-r3s-l7B14).
- **Modelo explicado:** versión del notebook del modelo documentada en español, etapa por etapa y línea por línea, con el mismo código.
- **Documentación en español:** README y los 13 documentos traducidos en [`docs/es/`](README.md).
- **Calendario:** los juegos 6 y 7 de la Serie Mundial 2026, que no hicieron falta, seguían como programados en la API; ahora los juegos no completados con fecha pasada se excluyen del calendario y de los pronósticos ([03](03_Evaluacion_de_Fuentes.md), hallazgo 17).

---

## Lecciones

- Perfilar la fuente antes de modelar: la mayoría de los errores evitados en v2 salieron de casos especiales encontrados en la evaluación.
- Conciliar contra una verdad externa, como las posiciones y estadísticas oficiales, y no solo con controles internos.
- Hacer que cada paso se pueda volver a ejecutar: watermarks, `MERGE` idempotente y archivos guardados una sola vez.
- Probar en el mismo modo SQL que producción, ANSI.
