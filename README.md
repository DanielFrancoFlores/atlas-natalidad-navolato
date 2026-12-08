# Atlas Interactivo de Navolato: Territorio, Población y Natalidad

Aplicación web interactiva de análisis geoestadístico y modelado predictivo sobre la dinámica demográfica y de natalidad en el municipio de Navolato, Sinaloa (2020–2025).

## 1. Objetivo del Proyecto
Desarrollar un producto de datos funcional que integre información demográfica oficial y cartografía territorial para analizar el comportamiento de la natalidad por localidad en Navolato, identificar patrones espaciales y generar proyecciones mediante aprendizaje automático.

## 2. Fuentes de Datos (Entrada y Salida)
* **Base de datos de entrada:**
  * **Censo de Población y Vivienda 2020 (INEGI - ITER Sinaloa):** Población total (`POBTOT`), mujeres en edad fértil de 15 a 49 años (`P_15A49_F`), altitud y coordenadas geográficas oficiales por localidad.
  * **Estadística de Nacimientos Registrados (INEGI - ENR 2020–2025):** Serie histórica anual de nacimientos registrados de madres residentes en el municipio de Navolato (`25 018`).
  * **Cartografía OpenStreetMap (OSM):** Perímetro municipal, red vial principal y cuerpos de agua (Río Culiacán y canales de riego).
* **Base de datos de salida:**
  * `data_clean/dataset_navolato.csv`: Conjunto de datos integrado (498 registros correspondientes a 83 localidades reales de Navolato entre 2020 y 2025) con variables geográficas calculadas y descarga directa en CSV de las predicciones y errores del modelo desde la interfaz.

## 3. Estructura del Repositorio
* `app.py`: Interfaz web interactiva desarrollada en Streamlit con visualización cartográfica (Folium), análisis estadístico (SciPy/Plotly) y modelado predictivo.
* `navolato_datos_inegi.py`: Script de extracción, limpieza, conversión de coordenadas DMS a decimales y cruce espacial (GeoPandas).
* `procesar_mapa.py`: Procesamiento y optimización de capas vectoriales `.geojson`.
* `requirements.txt`: Dependencias necesarias para el despliegue en la nube.
* `data_clean/`: Capas geográficas limpias y base de datos procesada.

## 4. Metodología Estadística y Modelado ML
1. **Análisis Descriptivo e Inferencial:** Cálculo de medidas de tendencia central y dispersión por vocación territorial (`urbana`, `agrícola`, `costera`, `rural`), matriz de correlación de Pearson y prueba *t* de Student (Welch) para contrastar diferencias entre zonas urbanas y rurales.
2. **Modelado Predictivo e Interpretabilidad (XAI):**
   * Comparación entre **Regresión Lineal** (modelo base) y **Random Forest Regressor** (150 estimadores).
   * Evaluación visual mediante métricas ($R^2$, MAE, RMSE), gráfico de valores reales contra predichos y análisis de residuos.
   * Interpretabilidad mediante la **Importancia de Variables** (`feature_importances_`) y simulador interactivo para proyectar escenarios futuros.

## 5. Ética, Privacidad y Visualización Responsable
* Todos los datos utilizados son de acceso público oficial y están agregados a nivel localidad, garantizando el anonimato y la protección de datos personales.
* Las visualizaciones mantienen escalas proporcionales con inicio en cero en los ejes de comparación para evitar interpretaciones sesgadas.

* ## 6. Integrantes del equipo:
* Daniel Rigoberto Franco Flores
* Jorge Luis Robles Valentin
* Jesús Santiago Haros Zazueta
* Jesús Gabriel Urquidez Pérez
* https://atlas-natalidad-navolato-8go9sjskldeefnndef7fwe.streamlit.app/

### Tambien nos ayudo en el proceso la Dr. Lidia Yadira Pérez Aguilar
