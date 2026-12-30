# Modelo de Probabilidad de Victoria: Ficha del Modelo

## MLB Performance Intelligence Platform

| Elemento | Valor |
|---|---|
| Pregunta | ¿Qué probabilidad tiene el equipo local de ganar este juego? |
| Notebooks | `src/gold/05_Gold_Game_Features` para las variables y `src/ml/01_Win_Probability_Model` para entrenar y puntuar |
| Versión explicada en español | [`src/ml/01_Win_Probability_Model_Documentado_ES`](../../src/ml/01_Win_Probability_Model_Documentado_ES.ipynb): el mismo código, con cada etapa y cada línea comentada |
| Resultado | `gold.game_predictions.home_win_prob` para juegos completados (prueba histórica) y por jugar |
| Modelo seleccionado | Regresión logística con variables estandarizadas |
| Datos de entrenamiento | Temporada regular y postemporada 2024–2025, 4,949 juegos |
| Datos de prueba | Temporada 2026 completa, 2,469 juegos que el modelo nunca vio |
| Última evaluación | 28 de diciembre de 2026 |

## Variables: local menos visitante, conocidas antes del primer lanzamiento

| Variable | Significado | Coeficiente estandarizado |
|---|---|---|
| `d_run_diff` | Diferencial de carreras por juego hasta la fecha | +0.180 |
| `d_win_pct` | % de victorias hasta la fecha | +0.142 |
| `d_split` | Récord en casa del local contra récord de visita del visitante | −0.120 |
| `d_starter_kbb` | Ponches menos bases por bolas, en %, del abridor | +0.098 |
| `d_starter_fip` | FIP del abridor | +0.040 |
| `park_factor` | Carreras por juego en el estadio contra la liga, solo con temporadas anteriores | −0.040 |
| `d_last10` | % de victorias en los últimos 10 | +0.022 |
| `d_bullpen_fatigue` | Outs lanzados por el bullpen en los 3 días anteriores | −0.016 |
| `d_rest` | Días desde el juego anterior, hasta un máximo de 5 | +0.015 |
| `d_bullpen_era` | ERA del bullpen hasta la fecha | −0.004 |
| `is_postseason` | Juego de postemporada | −0.004 |

Al comienzo de la temporada, los valores acumulados se acercan a los de la temporada anterior con un peso previo de 20 juegos, para que las cifras de abril no dependan de un puñado de juegos.

## Resultados en la temporada de prueba 2026

| Modelo | Precisión | Log loss | Brier | ROC AUC |
|---|---|---|---|---|
| **Regresión logística, seleccionado** | **56.1 %** | **0.682** | **0.244** | 0.576 |
| Gradient boosting | 53.5 % | 0.692 | 0.249 | 0.548 |
| Línea base: siempre el local | 52.9 % | 0.692 | 0.249 | 0.500 |
| Línea base: el de mejor récord | 54.1 % | 0.697 | 0.252 | 0.541 |

La selección usa el menor log loss, es decir, las probabilidades más honestas, y no la precisión. El gradient boosting se ajusta mejor a las temporadas de entrenamiento, con 64.2 %, pero generaliza peor: está sobreajustado.

## Calibración en 2026

| Probabilidad pronosticada del favorito | Juegos | Pronosticado | Real |
|---|---|---|---|
| 50–55 % | 1,105 | 52.4 % | 52.3 % |
| 55–60 % | 846 | 57.4 % | 55.7 % |
| 60–65 % | 374 | 62.0 % | 63.9 % |
| 65–70 % | 126 | 66.9 % | 66.7 % |
| 70 % o más | 18 | 71.7 % | 72.2 % |

## Límites

- En el béisbol, cada juego está cerca de una moneda al aire; los buenos modelos públicos aciertan entre 55 y 60 %. El valor está en las probabilidades calibradas, no en la certeza.
- Las alineaciones, las lesiones y el clima no están en las variables.
- La plataforma muestra las probabilidades para análisis; no son recomendaciones de apuestas.

## Pendiente para la temporada 2027

Cuando se completen los primeros juegos de 2027, el notebook tomará esa temporada como prueba por defecto, porque usa la última temporada regular con juegos completados. Con pocos juegos, las métricas serían inestables. Antes del primer juego, el 24 de marzo de 2027, hay que fijar el parámetro `test_season = 2026` hasta que 2027 tenga suficientes juegos. Ver la [Hoja de Ruta](13_Hoja_de_Ruta.md).
