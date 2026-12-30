# Hoja de Ruta y Mejoras

## MLB Performance Intelligence Platform

Dónde está la plataforma hoy, qué mejorar de lo que existe y qué capacidades nuevas se podrían construir. Los elementos se ordenan por **valor ÷ esfuerzo** y se marcan con el requerimiento al que sirven.

---

## 1. Estado actual: v2.3.2, diciembre de 2026

| Área | Estado |
|---|---|
| Ingesta | 6 endpoints de la MLB Stats API, incremental, deduplicación con SHA-256, historia 2024–2026 completa |
| Lakehouse | Bronze → Silver con MERGE → Gold, más de 20 objetos de KPIs, esquema estrella |
| Calidad | 14 controles, 14 de 14 aprobados el 28 de diciembre de 2026; 90/90 conciliado con las posiciones oficiales |
| Modelo | Probabilidad de victoria: 56.1 % en la temporada 2026 completa, no vista en el entrenamiento, contra 52.9 % de la línea base |
| Automatización | Lakeflow Job de 13 tareas, despliegue continuo, 5 intentos de publicación al día y horario semanal en temporada baja |
| Consumo | Plataforma web bilingüe de 9 páginas, modelo de Power BI |
| Documentación | 13 documentos en inglés y en español, arquitectura editable en draw.io ES/EN, video de 15 minutos |
| Temporada | 2026 cerrada el 28 de octubre; temporada baja con ejecución semanal hasta el 14 de marzo de 2027 |

**Límites conocidos:** cuota diaria de Free Edition; Gold se recalcula completo en cada ejecución; la página web es un solo HTML de unos 12 MB; no hay pruebas de CI en los pull requests; no hay estado de plantillas ni lesiones; el modelo solo usa variables de nivel equipo.

---

## 2. Pendientes con fecha

| Fecha límite | Pendiente | Por qué |
|---|---|---|
| Antes del 24 de marzo de 2027 | Fijar `test_season = 2026` en el job, o una regla de cantidad mínima de juegos, hasta que 2027 tenga suficientes juegos completados | Por defecto, el modelo toma como prueba la última temporada regular con juegos; con pocos juegos de 2027 sus métricas serían inestables |
| 15 de marzo de 2027 | Confirmar que el job vuelve a correr todos los días y que la página muestra los abridores probables del primer juego | El despliegue cambia solo el horario a diario desde esa fecha |
| Durante la primera semana de la temporada | Revisar que DQ-014 avise de temporadas de equipo incompletas mientras avanza 2027 y que las posiciones oficiales se concilien | Es la primera temporada que empieza con la plataforma en producción |
| Antes del inicio de 2027 | Agregar `2027` al parámetro `seasons` del job para futuras cargas históricas | El modo diario ya sigue el calendario solo; el parámetro solo afecta las cargas con `mode=backfill` |

---

## 3. Mejoras a lo que existe

| # | Mejora | Por qué | Esfuerzo | Prioridad |
|---|---|---|---|---|
| I-1 | **Gold incremental**: recalcular solo las temporadas que tocó la ejecución | Gold reconstruye 3 temporadas cada día; ahí se va la mayor parte del cómputo y de la cuota | M | ⭐⭐⭐ |
| I-2 | **Reentrenar el modelo cada semana y puntuar cada día** | Entrenar en cada ejecución agrega cómputo sin cambiar mucho el modelo | S | ⭐⭐⭐ |
| I-3 | **Dividir la exportación web** en un JSON pequeño por página, cargado cuando se necesita | Primera carga más rápida, de 12 MB a menos de 1 MB, y mejor en el celular | M | ⭐⭐⭐ |
| I-4 | **CI en los pull requests**: `pytest` y `tests/local_run.py` con 3 días de muestra y respuestas de la API guardadas | Detectar cambios que rompen algo antes del despliegue de las 05:31 | S | ⭐⭐⭐ |
| I-5 | **Targets `dev` y `prod` en el Asset Bundle** con catálogos separados | Probar cambios en Databricks sin tocar las tablas de producción | S | ⭐⭐ |
| I-6 | **Página de salud del pipeline**: duración, filas por tarea, tendencia de calidad y frescura desde `metadata.*` | Muestra madurez operativa y detecta lentitud antes de que falle | S | ⭐⭐ |
| I-7 | **Monitoreo de la calibración del modelo**: Brier semanal y curva de confiabilidad en una tabla, con alerta si se desvía | Un modelo que se degrada en silencio es peor que no tener modelo | S | ⭐⭐ |
| I-8 | **Alerta de cambios de esquema**: marcar campos JSON nuevos o faltantes en Bronze | La API no está documentada; mejor un aviso temprano que un Silver roto | S | ⭐⭐ |
| I-9 | **Liquid clustering** en los hechos grandes (`fact_batting_game`, `fact_pitching_game`) por temporada y jugador | Páginas de jugador y actualización de Power BI más rápidas | S | ⭐ |
| I-10 | **Revisión de accesibilidad** de la web: contraste, navegación con teclado y textos alternativos en los gráficos | Más alcance; buena práctica para cualquier dashboard público | S | ⭐ |

Esfuerzo: S = unas horas · M = uno o dos días · L = una semana o más.

---

## 4. Capacidades nuevas

| # | Capacidad | Qué responde | Fuente | Esfuerzo |
|---|---|---|---|---|
| N-1 | **Estado de plantillas y transacciones** | Quién está lesionado, fue cambiado o subió hoy | MLB Stats API `/transactions` y endpoints de plantillas | M |
| N-2 | **Mejor modelo de victoria**: alineaciones confirmadas, forma reciente del abridor, cansancio del bullpen, estadio y clima | Subir la precisión hacia el 57–58 % de los buenos modelos públicos | Alineaciones en `/game/{pk}/feed/live`; clima de una API pública | M |
| N-3 | **Proyecciones de jugadores**: OPS y ERA para el resto de la temporada con regresión a la media | "¿Qué podemos esperar de él el resto del año?" | Hechos Silver existentes | M |
| N-4 | **Datos por lanzamiento**: tipo, velocidad y ubicación | Mezcla de lanzamientos y tendencia de velocidad por lanzador | `/game/{pk}/feed/live` | L |
| N-5 | **Preguntas en lenguaje natural** con un espacio de Databricks Genie o un dashboard AI/BI sobre Gold | "¿Cómo les fue a los lanzadores dominicanos en septiembre?" sin escribir SQL | Esquema estrella de Gold | S |
| N-6 | **Resumen diario por correo o Telegram**: resultados de ayer, líneas de los dominicanos y elecciones del modelo para hoy | Contenido para seguidores; prueba que los datos se actualizan cada día | Exportación Gold | S |
| N-7 | **Spring training y Clásico Mundial de Béisbol** | Cobertura fuera de la temporada regular | Los mismos endpoints con otros valores de `gameType` | S |
| N-8 | **Prospectos de ligas menores**, Triple-A y Doble-A | Seguir a los prospectos dominicanos antes de que lleguen a MLB | `sportId=11,12` | M |
| N-9 | **API pública de la capa Gold**: JSON de solo lectura por equipo y jugador | Que otros construyan sobre los datos limpios | JSON estático en GitHub Pages | S |

---

## 5. Secuencia sugerida

| Versión | Contenido | Objetivo |
|---|---|---|
| **v2.4, Eficiencia** | I-1, I-2, I-4, I-8 | Menos cómputo diario y cambios más seguros |
| **v2.5, Experiencia** | I-3, I-6, I-10, N-6 | Sitio más rápido, salud visible y resumen diario |
| **v3.0, Conocimiento** | N-1, N-2, N-3, I-7 | Mejores pronósticos y proyecciones |
| **v3.x, Profundidad** | N-4, N-5, N-8 | Análisis por lanzamiento, preguntas en lenguaje natural y ligas menores |

---

## 6. Ideas para el portafolio

- ✅ Hecho en diciembre de 2026: un video de recorrido de 15 minutos por la arquitectura y la plataforma en vivo, [en YouTube](https://youtu.be/9-r3s-l7B14).
- Una publicación de **lecciones aprendidas**: el caso de Danny Jansen, la cuota de Free Edition y los juegos pospuestos.
- Un **GIF** al inicio del README con la página de jugador y la vista de enfrentamientos.
- Reutilizar la misma arquitectura en otro deporte, como NBA o fútbol, para mostrar que el patrón se puede llevar a otros dominios.
