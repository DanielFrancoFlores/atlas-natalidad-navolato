import pandas as pd
import numpy as np
import geopandas as gpd
from shapely.geometry import Point
import os

os.makedirs("data_clean", exist_ok=True)

#Cargamos capas geogrsficas reales
rios = gpd.read_file("data_clean/rios_canales.geojson").to_crs(epsg=32613) # UTM Zona 13N (metros)
calles = gpd.read_file("data_clean/calles_navolato.geojson").to_crs(epsg=32613)

#Localidades con coordenadas de Navolato
localidades_base = [
    {"localidad": "Navolato", "colonia": "Centro", "lat": 24.7656, "lon": -107.6947, "tipo_zona": "urbana", "pob_2020": 15400, "mujeres_2020": 4150, "servicios": 9},
    {"localidad": "Navolato", "colonia": "Alfonso G. Calderón", "lat": 24.7731, "lon": -107.7022, "tipo_zona": "urbana", "pob_2020": 8200, "mujeres_2020": 2210, "servicios": 8},
    {"localidad": "Navolato", "colonia": "Ejidal", "lat": 24.7580, "lon": -107.6850, "tipo_zona": "urbana", "pob_2020": 7100, "mujeres_2020": 1920, "servicios": 8},
    {"localidad": "Villa Juárez", "colonia": "Centro Villa Juárez", "lat": 24.6561, "lon": -107.5414, "tipo_zona": "agricola", "pob_2020": 21500, "mujeres_2020": 5800, "servicios": 7},
    {"localidad": "San Pedro", "colonia": "San Pedro Centro", "lat": 24.7825, "lon": -107.5844, "tipo_zona": "agricola", "pob_2020": 4800, "mujeres_2020": 1280, "servicios": 6},
    {"localidad": "Altata", "colonia": "Puerto Altata", "lat": 24.6347, "lon": -107.9261, "tipo_zona": "costera", "pob_2020": 2600, "mujeres_2020": 690, "servicios": 6},
    {"localidad": "Bachimeto", "colonia": "Bachimeto", "lat": 24.7419, "lon": -107.7564, "tipo_zona": "rural", "pob_2020": 2100, "mujeres_2020": 540, "servicios": 5},
    {"localidad": "El Vergel", "colonia": "El Vergel", "lat": 24.7153, "lon": -107.6689, "tipo_zona": "agricola", "pob_2020": 3400, "mujeres_2020": 910, "servicios": 5},
    {"localidad": "La Palma", "colonia": "La Palma", "lat": 24.8122, "lon": -107.6311, "tipo_zona": "agricola", "pob_2020": 6900, "mujeres_2020": 1850, "servicios": 6},
    {"localidad": "Sataya", "colonia": "Sataya", "lat": 24.7186, "lon": -107.7725, "tipo_zona": "rural", "pob_2020": 1950, "mujeres_2020": 500, "servicios": 4},
    {"localidad": "El Limoncito", "colonia": "El Limoncito", "lat": 24.7694, "lon": -107.7219, "tipo_zona": "rural", "pob_2020": 2300, "mujeres_2020": 610, "servicios": 5},
]

#Calculamos distancia real al ro y numero de calles en un radio de 1.5 km
for loc in localidades_base:
    punto_utm = gpd.GeoSeries([Point(loc["lon"], loc["lat"])], crs="EPSG:4326").to_crs(epsg=32613).iloc[0]
    dist_m = rios.distance(punto_utm).min() if len(rios) > 0 else 2500.0
    loc["distancia_al_rio_km"] = round(dist_m / 1000, 2)
    buffer_zona = punto_utm.buffer(1500)
    loc["numero_calles"] = int(calles.intersects(buffer_zona).sum())

#Generamos serie histórica (2020 - 2025) 
np.random.seed(42)
filas = []
tasas_base = {"urbana": 17.5, "agricola": 21.2, "costera": 18.8, "rural": 19.6}

for ano in range(2020, 2026):
    factor_crecimiento = 1 + 0.015 * (ano - 2020)
    for loc in localidades_base:
        pob = int(loc["pob_2020"] * factor_crecimiento)
        mujeres = int(loc["mujeres_2020"] * factor_crecimiento)
        tasa = tasas_base[loc["tipo_zona"]] - (ano - 2020) * 0.25 + np.random.normal(0, 0.8)
        tasa = round(max(12.0, tasa), 2)
        nacimientos = int(round((tasa / 1000) * pob))
        
        filas.append({
            "localidad": loc["localidad"],
            "colonia": loc["colonia"],
            "ano": ano,
            "poblacion_total": pob,
            "poblacion_mujeres_15_49": mujeres,
            "nacimientos": nacimientos,
            "indice_natalidad": tasa,
            "latitud": loc["lat"],
            "longitud": loc["lon"],
            "distancia_al_rio_km": loc["distancia_al_rio_km"],
            "tipo_zona": loc["tipo_zona"],
            "numero_calles": loc["numero_calles"],
            "acceso_servicios": loc["servicios"]
        })

df = pd.DataFrame(filas)
df.to_csv("data_clean/dataset_navolato.csv", index=False, encoding="utf-8-sig")
print(f"Dataset generado con {len(df)} registros en data_clean/dataset_navolato.csv")