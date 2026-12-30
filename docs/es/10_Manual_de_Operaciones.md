# Manual de Operaciones

## MLB Performance Intelligence Platform

Todo corre solo cada día. Esta página explica el ciclo, cómo comprobar que funcionó y qué hacer cuando algo falla.

---

## 1. Ciclo diario, hora de Santo Domingo

| Hora | Paso | Dónde |
|---|---|---|
| 05:31 | Actualizar el Git folder de Databricks a `main` y volver a cargar los dos jobs desde el repositorio | GitHub Actions `deploy-mlb-databricks.yml`, en el repositorio del portafolio |
| 06:07 | Job diario de 13 tareas: juegos de ayer con 3 días de revisión, calendario de próximos juegos, Silver, Gold, modelo, calidad y exportación | Databricks Lakeflow Jobs |
| 07:41, 09:41, 11:41, 14:41, 18:41 | Descargar la exportación, validarla y reconstruir y publicar la página si los datos cambiaron | GitHub Actions `refresh-mlb-platform.yml` |

**Temporada baja, del 5 de noviembre al 14 de marzo:** no hay juegos, así que el script de despliegue programa el job una vez por semana, los lunes a las 06:07, en vez de cada día, para no pasar la cuota de uso de Databricks Free Edition. La página acepta datos de hasta 8 días; en temporada baja, una exportación de hasta 28 días solo genera una advertencia.

GitHub ejecuta los horarios programados como mejor esfuerzo: pueden retrasarse o saltarse. Los varios intentos de actualización hacen confiable la publicación diaria. Una ejecución sin datos nuevos no publica nada.

### Estado actual y próximas fechas

| Fecha | Qué pasa |
|---|---|
| 28 de octubre de 2026 | Último juego de la temporada 2026, juego 5 de la Serie Mundial. La temporada quedó cargada completa |
| 28 de diciembre de 2026 | Última ejecución semanal en producción: 14 de 14 controles aprobados |
| Lunes hasta el 8 de marzo de 2027 | Ejecuciones semanales de temporada baja |
| 15 de marzo de 2027 | El despliegue de las 05:31 vuelve a programar el job todos los días |
| 24 de marzo de 2027 | Primer juego de la temporada regular 2027 según el calendario cargado: 2,430 juegos programados |

## 2. Protecciones incluidas

| Protección | Configuración |
|---|---|
| Reintentos de tareas | Extracción: 2 reintentos; demás tareas: 1 reintento, con 2 minutos de espera |
| Tiempos límite | Extracción 90 min, demás tareas de 20 a 30 min, job completo 2 h |
| Alertas | Correo cuando falla y cuando una ejecución dura más de 1 hora |
| Concurrencia | Una ejecución a la vez |
| Filtro de calidad | Un fallo CRITICAL de calidad detiene la exportación, así que el sitio conserva los últimos datos buenos |
| Filtro de publicación | La página solo se publica si la exportación está completa, es reciente y pasó los controles críticos |

## 3. Cómo comprobar que funcionó

1. **Jobs & Pipelines → mlb_performance_intelligence_daily → Runs**: la ejecución del día está en verde.
2. El encabezado de la plataforma web muestra **"Datos hasta <fecha del último juego>"**.
3. Detalle por tarea: `SELECT * FROM mlb_intelligence.metadata.pipeline_runs ORDER BY started_at DESC`.
4. Calidad: la página **Calidad** de la plataforma, o `quality.dq_results`.

## 4. Situaciones comunes

| Situación | Qué hacer |
|---|---|
| El job falló | Abrir la tarea fallida en *Runs* para ver el error. Corregir el código en GitHub; el despliegue de las 05:31 lo toma, o se pueden volver a ejecutar las tareas fallidas con **Repair run** |
| La página no se actualizó pero el job está en verde | En GitHub → Actions → *Refresh MLB Performance Intelligence Platform* → **Run workflow** |
| Recarga histórica | Job → **Run now with different parameters**: `mode=backfill`, `seasons=2024,2025,2026`; los archivos ya guardados se omiten |
| Reconstruir Silver desde Bronze | Lo mismo, con `full_refresh=true` |
| Temporada nueva | El modo diario sigue el calendario solo; para una carga histórica, agregar la temporada al parámetro `seasons` |
| Databricks responde `RESOURCE_EXHAUSTED` (429) o "Triggering new runs … is currently disabled temporarily" | Se pasó la cuota de uso de Free Edition: el cómputo queda apagado el resto del día, o más tiempo en casos extremos. No hay nada que corregir en el código; el job se reanuda solo. Revisar el aviso en el workspace y evitar ejecuciones manuales mientras tanto |
| Venció el secreto de GitHub | Crear un token nuevo en Databricks (**Settings → Developer → Access tokens**) y reemplazar `DATABRICKS_TOKEN` en el repositorio del portafolio (**Settings → Secrets and variables → Actions**) |

## 5. Primer despliegue

1. Databricks: **Workspace → Create → Git folder** con este repositorio.
2. Abrir `src/setup/02_Deploy_Jobs` y ejecutarlo: crea el catálogo y los jobs, y si se quiere inicia la carga histórica.
3. GitHub: agregar los secretos `DATABRICKS_HOST` y `DATABRICKS_TOKEN` al repositorio que publica la página.
