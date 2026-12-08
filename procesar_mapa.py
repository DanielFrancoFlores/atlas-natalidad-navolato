import geopandas as gpd
import os

os.makedirs("data_clean", exist_ok=True)
ruta_shape = "planet_-108.079_24.8_bb2a757a-shp/shape"

print("Cargando perímetro municipal de Navolato")
municipio = gpd.read_file("data_clean/perimetro_navolato.geojson")

#Calles
print("Procesando calles principales")
calles = gpd.read_file(f"{ruta_shape}/roads.shp")
if "type" in calles.columns:
    vias = calles[calles["type"].isin(["trunk", "primary", "secondary", "tertiary", "residential"])]
else:
    vias = calles

calles_navolato = gpd.clip(vias, municipio)
cols_calles = [c for c in ["geometry", "name", "type"] if c in calles_navolato.columns]
calles_navolato[cols_calles].to_file("data_clean/calles_navolato.geojson", driver="GeoJSON")
print(f"-> {len(calles_navolato)} tramos de calles guardados.")

#Rios y canales
print("Procesando ríos y canales...")
agua = gpd.read_file(f"{ruta_shape}/waterways.shp")
agua_navolato = gpd.clip(agua, municipio)
cols_agua = [c for c in ["geometry", "name", "type"] if c in agua_navolato.columns]
agua_navolato[cols_agua].to_file("data_clean/rios_canales.geojson", driver="GeoJSON")
print(f"-> {len(agua_navolato)} ríos y canales guardados.")

#Localidades / puntos de interes (busca places.shp o points.shp)
print("Procesando localidades y puntos")
archivo_lugares = f"{ruta_shape}/places.shp" if os.path.exists(f"{ruta_shape}/places.shp") else f"{ruta_shape}/points.shp"
lugares = gpd.read_file(archivo_lugares)
lugares_navolato = gpd.clip(lugares, municipio)
cols_lugares = [c for c in ["geometry", "name", "type"] if c in lugares_navolato.columns]
lugares_navolato[cols_lugares].to_file("data_clean/localidades_navolato.geojson", driver="GeoJSON")
print(f"   -> {len(lugares_navolato)} localidades/puntos guardados.")

print("\nlas 4 capas geográficas cargadas de forma local en data_clean")