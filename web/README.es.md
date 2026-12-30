# Plataforma web

*[English](README.md) · Español*

Explorador de una sola página construido a partir de la exportación de la capa Gold (`src/exports/01_Web_Platform_Export`). En vivo: https://stanly06.github.io/mlb-intelligence/

```bash
python web/build.py /ruta/a/mlb_web_data.json   # -> web/dist/index.html, autocontenido, unos 12 MB
```

| Página | Contenido |
|---|---|
| Liga | Indicadores contra la temporada anterior, tendencias mensuales, rankings de ofensiva y pitcheo por equipo, posiciones por división, diferencial contra victorias y suerte pitagórica |
| Equipo | Logo, récord y divisiones, trayectoria de la temporada, mejores bateadores y lanzadores, últimos 10 juegos |
| Jugador | Buscador, foto, equipo actual, perfil, tarjetas de temporada con su puesto en MLB, línea completa de bateo o pitcheo, gráfico de forma, juegos y todas las temporadas |
| Enfrentamientos | Dos equipos: récord de la temporada e histórico, y cada encuentro |
| Líderes | Líderes en tasas entre calificados y en totales |
| Países | Cualquier país de nacimiento, República Dominicana por defecto: parte de la liga, mejores jugadores, jornada más reciente y tabla de todos los países |
| Pronósticos | Probabilidad de victoria de cada próximo juego con los factores que más pesan, precisión y calibración del modelo, y comparación opcional con los momios que escribe el usuario |
| Calendario | Juegos por temporada, mes, liga y equipo, con resultados, abridores probables y la elección del modelo |
| Calidad | Resultados más recientes de los controles de calidad |

Filtros: temporada, tipo de temporada (regular o postemporada) e idioma (ES/EN).
Los logos se cargan desde `mlbstatic.com` (© MLB) y las fotos de los jugadores desde la MLB o, si la MLB devuelve una imagen genérica, desde ESPN; si un sitio bloquea las imágenes externas, la página muestra la abreviatura del equipo o las iniciales del jugador.
