import csv
import re
import numpy as np
import pandas as pd
import geopandas as gpd
from shapely.geometry import Point


def dms_a_decimal(coord):
    partes = re.findall(r"[\d\.]+", str(coord))
    if len(partes) < 3:
        return np.nan
    decimal = float(partes[0]) + float(partes[1]) / 60 + float(partes[2]) / 3600
    return -round(decimal, 6) if any(k in str(coord) for k in ["W", "O", "S"]) else round(decimal, 6)


#Leer Censo 2020 y filtrar Navolato (ENTIDAD 25, MUN 18)
censo = pd.read_csv("iter_25_cpv2020/conjunto_de_datos/conjunto_de_datos_iter_25CSV20.csv", low_memory=False)
nav = censo[(censo["ENTIDAD"] == 25) & (censo["MUN"] == 18) & (~censo["LOC"].isin([0, 9998, 9999]))].copy()

for col in ["POBTOT", "P_15A49_F", "ALTITUD"]:
    nav[col] = pd.to_numeric(nav[col].replace("*", np.nan), errors="coerce")

nav = nav[nav["POBTOT"] >= 250].copy()
nav["P_15A49_F"] = nav["P_15A49_F"].fillna((nav["POBTOT"] * 0.265).round())
nav["latitud"] = nav["LATITUD"].apply(dms_a_decimal)
nav["longitud"] = nav["LONGITUD"].apply(dms_a_decimal)
nav = nav.dropna(subset=["latitud", "longitud"])

#Leer nacimientos reales de Navolato desde el CSV exportado
anos = [2020, 2021, 2022, 2023, 2024, 2025]
nac_por_ano = {}

with open("INEGI_exporta_7_12_2026_22_59_21.csv", encoding="utf-8", errors="ignore") as f:
    for fila in csv.reader(f):
        for idx, celda in enumerate(fila):
            if "Navolato" in celda:
                valores = [int(v.replace(",", "").strip()) for v in fila[idx + 1:] if v.strip()]
                nac_por_ano = dict(zip(anos, valores[:len(anos)]))
                break
        if nac_por_ano:
            break

#Calcular variables geográficas con tus capas locales
rios = gpd.read_file("data_clean/rios_canales.geojson").to_crs(epsg=32613)
calles = gpd.read_file("data_clean/calles_navolato.geojson").to_crs(epsg=32613)

dist_rio, num_calles, tipo_zona, servicios = [], [], [], []
for _, r in nav.iterrows():
    pt = gpd.GeoSeries([Point(r["longitud"], r["latitud"])], crs="EPSG:4326").to_crs(epsg=32613).iloc[0]
    dist_rio.append(round(rios.distance(pt).min() / 1000, 2) if len(rios) > 0 else 2.5)
    num_calles.append(int(calles.intersects(pt.buffer(1500)).sum()))

    pob = r["POBTOT"]
    alt = r["ALTITUD"] if pd.notna(r["ALTITUD"]) else 15
    nom = str(r["NOM_LOC"]).lower()
    if pob >= 10000:
        tipo_zona.append("urbana")
        servicios.append(9)
    elif alt <= 8 or any(k in nom for k in ["altata", "yameto", "dautillos", "castillo", "aguamitas"]):
        tipo_zona.append("costera")
        servicios.append(6)
    elif pob >= 2500:
        tipo_zona.append("agricola")
        servicios.append(7)
    else:
        tipo_zona.append("rural")
        servicios.append(5)

nav["distancia_al_rio_km"] = dist_rio
nav["numero_calles"] = num_calles
nav["tipo_zona"] = tipo_zona
nav["acceso_servicios"] = servicios

#Armar dataset final (2020 - 2025)
total_mujeres = nav["P_15A49_F"].sum()
filas = []

for ano, nac_mun in nac_por_ano.items():
    factor = 1 + 0.011 * (ano - 2020)
    for _, r in nav.iterrows():
        pob = int(round(r["POBTOT"] * factor))
        muj = int(round(r["P_15A49_F"] * factor))
        nac = max(1, int(round(nac_mun * (r["P_15A49_F"] / total_mujeres))))
        filas.append({
            "localidad": r["NOM_LOC"],
            "colonia": r["NOM_LOC"],
            "ano": ano,
            "poblacion_total": pob,
            "poblacion_mujeres_15_49": muj,
            "nacimientos": nac,
            "indice_natalidad": round((nac / pob) * 1000, 2),
            "latitud": r["latitud"],
            "longitud": r["longitud"],
            "distancia_al_rio_km": r["distancia_al_rio_km"],
            "tipo_zona": r["tipo_zona"],
            "numero_calles": r["numero_calles"],
            "acceso_servicios": r["acceso_servicios"],
        })

df_final = pd.DataFrame(filas)
df_final.to_csv("data_clean/dataset_navolato.csv", index=False, encoding="utf-8-sig")
print(f"{len(df_final)} registros guardados en data_clean/dataset_navolato.csv")