# Documento de Requerimientos de Negocio

## MLB Performance Intelligence Platform

| Atributo | Detalle |
|---|---|
| **Proyecto** | MLB Performance Intelligence Platform, versión 2 de *MLB Daily Games ETL Pipeline* |
| **Documento** | Documento de Requerimientos de Negocio (BRD) |
| **Versión** | 2.1 (diciembre de 2026) |
| **Estado** | En producción: ejecución diaria automática en temporada, semanal en temporada baja; plataforma web publicada |
| **Responsable** | Stanly Fernández |
| **Plataforma** | Databricks Free Edition · Unity Catalog · Delta Lake · Power BI |
| **Fuente** | MLB Stats API (`statsapi.mlb.com`), pública y sin clave |
| **Plataforma en vivo** | https://stanly06.github.io/mlb-intelligence/ |
| **Cambio en 2.1** | Estado de entrega actualizado con la temporada 2026 completa y versión en español de toda la documentación |
| **Cambio en 2.0** | Entraron al alcance los pronósticos, el calendario, todos los países de nacimiento, la plataforma web y la publicación continua; se agregaron la matriz de trazabilidad y el estado de entrega |

---

## 1. Problema de negocio

Las decisiones en el béisbol, como armar una alineación, preparar un informe de scouting, elegir jugadores de fantasy, investigar apuestas o cubrir la jornada en los medios, dependen de responder rápido preguntas de rendimiento: *¿cómo viene este jugador? ¿este equipo es tan bueno como dice su récord? ¿cómo les ha ido a estos dos equipos entre sí este año?*

Los datos oficiales existen, pero son difíciles de usar:

- Están repartidos en **endpoints separados de la API**: calendario, un boxscore por juego, perfiles de jugadores, equipos y posiciones, todos en JSON muy anidado.
- Las estadísticas de los jugadores solo están disponibles **juego por juego** dentro de cada boxscore. Las líneas de temporada, la forma reciente y los rankings hay que calcularlos.
- La API tiene **particularidades operativas**: los juegos pospuestos y suspendidos aparecen dos veces, hay juegos que terminan antes de tiempo y los boxscores reciben correcciones de anotación días después.
- **No hay historia** en un solo lugar: comparar temporadas o reconstruir un enfrentamiento directo exige miles de llamadas.

El pipeline v1 solo cargaba el calendario del día anterior en un resumen diario con juegos y carreras totales. No tenía jugadores, ni historia de equipos, ni preguntas de negocio detrás.

## 2. Objetivo

Construir un Lakehouse automatizado que consolide todos los juegos de temporada regular y postemporada desde 2024 a **nivel de juego, equipo y jugador**; que calcule las métricas estándar y avanzadas que usan los analistas; que compruebe sus números contra las posiciones oficiales de la MLB; que pronostique los próximos juegos, y que sirva las respuestas en una plataforma web bilingüe y un modelo de Power BI, actualizados cada día sin pasos manuales.

## 3. Interesados y perfiles de usuario

| Perfil | Necesidad | Pregunta de ejemplo |
|---|---|---|
| Analista de equipo o de front office | Evaluar la fuerza de un equipo más allá del récord | ¿Qué equipos rindieron por encima o por debajo de su diferencial de carreras? |
| Scout o analista de desarrollo de jugadores | Seguir la temporada y la forma actual de un jugador | ¿El OPS de este bateador en sus últimos 15 juegos está por encima de su línea de temporada? |
| Periodista deportivo o creador de contenido | Datos rápidos y confiables para la cobertura diaria | ¿Cómo les fue anoche a los dominicanos? |
| Investigador de fantasy o apuestas | Enfrentamientos y tendencias | ¿Cuál es el récord entre estos dos equipos esta temporada? |
| Aficionado hispanohablante, público dominicano | Seguir a sus compatriotas y equipos en su idioma | ¿Cómo les fue anoche a los dominicanos y quién tiene más probabilidad de ganar hoy? |
| Responsable de la plataforma de datos | Datos confiables y automatizados | ¿Terminó la carga de anoche y cuadran los totales? |

## 4. Preguntas de negocio (resumen)

La lista completa, con fórmulas y tablas de destino, está en el [Catálogo de KPIs](02_Catalogo_de_KPIs.md).

**Equipos**
1. ¿Cuál es el récord, el diferencial de carreras y el rendimiento en casa y de visita de cada equipo por temporada?
2. ¿Qué equipos ganaron más o menos juegos de los que predicen sus carreras anotadas y permitidas (expectativa pitagórica)?
3. ¿Cómo rinde un equipo en juegos cerrados, de una carrera o en entradas extra, y cuál es su racha actual y su récord en los últimos 10?
4. ¿Cómo evolucionaron el récord y el diferencial de carreras juego a juego durante la temporada?

**Enfrentamientos**
5. ¿Cuándo se enfrentaron dos equipos, quién ganó y cuál es el récord directo de la temporada y desde 2024?

**Jugadores**
6. ¿Cuál es la línea de temporada de un jugador (AVG, OBP, SLG, OPS, HR, RBI; ERA, WHIP, K/9, FIP) y su posición en la liga?
7. ¿Está el jugador en racha o en baja? OPS de sus últimos 15 juegos y ERA de sus últimas 5 apariciones contra su acumulado de temporada.
8. ¿Quién lidera la liga entre los jugadores calificados?

**Jugadores por país, con foco en la República Dominicana**
9. ¿Cuántos jugadores de MLB nacieron en cada país, empezando por la República Dominicana, y qué parte de la producción de la liga representan cada temporada en jonrones y ponches?
10. ¿Quiénes son los mejores bateadores y lanzadores de un país y cómo les fue en la jornada más reciente?

**Liga y operación**
11. ¿Cuántos juegos se completaron o pospusieron por día, con su promedio de carreras, asistencia y duración?
12. ¿Terminó bien cada paso del pipeline y cuadran nuestros totales con las posiciones oficiales?

**Pronósticos y calendario**
13. ¿Quién tiene más probabilidad de ganar cada próximo juego, con qué abridores probables, y qué tan confiable ha sido el modelo?
14. ¿Cuál es el calendario completo por mes, liga y equipo, con resultados y la elección del modelo?

## 5. Alcance

| Dentro del alcance | Fuera del alcance (futuro) |
|---|---|
| Temporada regular (R) y postemporada (F, D, L, W), de 2024 a hoy | Spring training, juegos de exhibición, Juego de Estrellas |
| Líneas por juego de juego, equipo, bateo y pitcheo | Datos lanzamiento por lanzamiento o Statcast (velocidad de salida, efecto) |
| Perfil del jugador con país de nacimiento, equipo, liga, división y estadio | Salarios, contratos, lesiones, transacciones |
| Carga incremental diaria y carga histórica bajo demanda | Actualizaciones en tiempo real durante el juego |
| Controles de calidad y conciliación con las posiciones oficiales | Proyecciones de jugadores para el resto de la temporada |
| Probabilidad de victoria antes de cada próximo juego | Ligas menores, spring training, Clásico Mundial de Béisbol |
| Plataforma web bilingüe ES/EN y modelo de Power BI | Fuentes de datos de pago |

## 6. Requerimientos funcionales

| ID | Requerimiento |
|---|---|
| FR-01 | Extraer calendario, boxscores, jugadores, equipos, estadios y posiciones de la MLB Stats API. |
| FR-02 | Guardar cada respuesta cruda en un archivo de solo inserción con la URL, el estado HTTP, la hora de extracción y el SHA-256. |
| FR-03 | Cargar de forma incremental: solo se guardan y procesan las respuestas nuevas o cambiadas, y volver a ejecutar nunca duplica datos. |
| FR-04 | Permitir una carga histórica parametrizada por temporada y por rango de fechas. |
| FR-05 | Manejar bien los juegos pospuestos, suspendidos y terminados antes de tiempo: una fila por juego, y un juego completado nunca se sobrescribe. |
| FR-06 | Producir los KPIs de equipo, enfrentamientos, temporada y forma de jugadores, jugadores dominicanos y liga definidos en el catálogo de KPIs. |
| FR-07 | Exponer un esquema estrella de dimensiones y hechos para Power BI en el esquema Gold. |
| FR-08 | Registrar cada tarea con su estado, registros, duración y error, y ejecutar controles de calidad después de cada carga. |
| FR-09 | Hacer fallar la ejecución cuando falla un control crítico, incluida cualquier diferencia con las posiciones oficiales. |
| FR-10 | Ejecutarse automáticamente cada día sin pasos manuales. |
| FR-11 | Asignar a cada próximo juego una probabilidad de victoria usando solo información disponible antes del primer lanzamiento, y reportar la precisión en una temporada no vista. |
| FR-12 | Publicar desde la capa Gold una plataforma web bilingüe con vistas de liga, equipo, jugador, enfrentamientos, líderes, países, pronósticos, calendario y calidad. |
| FR-13 | Publicar solo una exportación reciente, completa y que pasó todos los controles críticos; si no, mantener en línea la última versión buena. |
| FR-14 | Desplegar automáticamente los cambios de código de GitHub a Databricks, con los secretos guardados fuera del código. |

## 7. Requerimientos no funcionales

- **Confiabilidad:** reintentos HTTP con espera exponencial; la ejecución falla si no se puede descargar más del 2 % de los boxscores; las tareas del Job tienen reintentos.
- **Auditabilidad:** cada fila de Bronze lleva su archivo de origen, tamaño, fecha de modificación, hora de ingesta e identificador de lote.
- **Rendimiento:** la carga histórica de una temporada, unos 2,500 boxscores, termina en minutos con solicitudes concurrentes; la ejecución diaria toca unos 50 juegos.
- **Mantenibilidad:** el código compartido de cliente de API, registro, MERGE, watermarks y esquemas vive en `src/shared/` y no se copia entre notebooks.
- **Costo:** corre en el cómputo serverless de Databricks Free Edition y en el hosting gratuito de GitHub Pages; en temporada baja el job corre una vez por semana para no pasar la cuota diaria de uso.
- **Usabilidad:** cada página funciona en español y en inglés y en el celular; si se bloquean las imágenes externas, como logos y fotos, se muestran textos en su lugar.

## 8. Criterios de éxito

| Criterio | Meta |
|---|---|
| Victorias, derrotas, carreras anotadas y permitidas de temporada regular contra las posiciones oficiales | 100 % de coincidencia en cada temporada de equipo cargada por completo |
| Suma de las carreras de los jugadores por juego contra las carreras del equipo | 100 % de coincidencia |
| Juegos completados con boxscore | 100 % |
| Juegos o líneas de jugador duplicadas | 0 |
| Ejecución diaria | Termina sin intervención; los fallos se avisan por correo |
| Modelo de probabilidad de victoria en una temporada no vista | Precisión mayor que la línea base de elegir siempre al local, con probabilidades calibradas |
| Frescura de los datos publicados | Los juegos de ayer en línea por la mañana durante la temporada; nunca con más de 8 días de atraso |

## 9. Supuestos, restricciones y riesgos

| Tipo | Descripción | Mitigación |
|---|---|---|
| Restricción | La MLB Stats API es pública pero no está documentada y puede cambiar sus campos. | `from_json` solo con campos declarados; el JSON crudo se guarda en Bronze para poder reconstruir Silver con `full_refresh`. |
| Riesgo | Límites de solicitudes o errores temporales. | Reintentos con espera, 8 solicitudes concurrentes y un umbral de fallos. |
| Riesgo | Correcciones de anotación después de terminado el juego. | El modo diario vuelve a revisar los boxscores de los últimos `lookback_days` días; las respuestas sin cambios se descartan por hash. |
| Supuesto | El país de nacimiento del perfil identifica a los jugadores nacidos en la República Dominicana. | Documentado en el catálogo de KPIs (DR-001). |
| Legal | Datos © MLB Advanced Media. | Uso no comercial en un portafolio, con atribución en el README. |

## 10. Trazabilidad de requerimientos

| Pregunta de negocio | Requerimiento | Objeto Gold | Página web | Validación |
|---|---|---|---|---|
| 1–4 Equipos | FR-06 | `team_season_summary`, `team_game_log` | Liga, Equipo | DQ-013 contra posiciones oficiales (90/90) |
| 5 Enfrentamientos | FR-06 | `head_to_head`, `fact_game` | Enfrentamientos | DQ-002 una fila por juego, DQ-004 marcador y ganador presentes |
| 6–8 Jugadores y forma | FR-06 | `player_season_batting`, `player_season_pitching`, `*_game_log` | Jugador, Líderes | DQ-009 y DQ-010 cuadran las carreras por juego |
| 9–10 Países | FR-06 | `country_season_summary`, `latest_game_day_lines` | Países | DQ-011 cada jugador tiene perfil con país de nacimiento |
| 11–12 Liga y operación | FR-08, FR-09 | `league_daily_summary`, `metadata.*`, `quality.dq_results` | Liga, Calidad | 14 controles por ejecución |
| 13 Pronósticos | FR-11 | `game_features`, `game_predictions`, `win_model_*` | Pronósticos | Temporada de prueba 2026: 56.1 % contra 52.9 % de la línea base |
| 14 Calendario | FR-06, FR-11 | `fact_game`, incluidos los juegos por jugar | Calendario | Calendario actualizado en cada ejecución |

## 11. Estado de entrega

Cifras de la última ejecución en producción, del 28 de diciembre de 2026, con las temporadas 2024 a 2026 completas.

| Requerimiento | Estado | Evidencia |
|---|---|---|
| FR-01 a FR-05 Ingesta e historia | ✅ Hecho | 7,418 juegos completados, todos con boxscore (DQ-001) |
| FR-06 y FR-07 KPIs y esquema estrella | ✅ Hecho | [Diccionario de Datos](05_Diccionario_de_Datos.md) |
| FR-08 y FR-09 Registro y control de calidad | ✅ Hecho | [Calidad y Validación](08_Calidad_y_Validacion.md): 14 de 14 controles aprobados |
| FR-10 Automatización diaria | ✅ Hecho | [Manual de Operaciones](10_Manual_de_Operaciones.md) |
| FR-11 Probabilidad de victoria | ✅ Hecho | [Modelo de Probabilidad de Victoria](09_Modelo_Probabilidad_Victoria.md) |
| FR-12 Plataforma web | ✅ Hecho | [Plataforma en vivo](https://stanly06.github.io/mlb-intelligence/) |
| FR-13 y FR-14 Control de publicación y despliegue continuo | ✅ Hecho | Workflows de GitHub Actions |

Próximos requerimientos y mejoras: [Hoja de Ruta](13_Hoja_de_Ruta.md).
