import streamlit as st
import pandas as pd
import numpy as np
import geopandas as gpd
import folium
from streamlit_folium import st_folium
import plotly.express as px
from scipy import stats
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

st.set_page_config(page_title="Atlas Interactivo de Navolato", layout="wide")

st.title("Atlas Interactivo de Navolato: Territorio, Población y Natalidad")
st.caption("Estudio geoestadístico y predictivo del municipio de Navolato, Sinaloa (Datos INEGI y OpenStreetMap)")

@st.cache_data
def cargar_capas():
    perimetro = gpd.read_file("data_clean/perimetro_navolato.geojson")
    calles = gpd.read_file("data_clean/calles_navolato.geojson")
    rios = gpd.read_file("data_clean/rios_canales.geojson")
    return perimetro, calles, rios

perimetro, calles, rios = cargar_capas()

#Barra lateral: Carga de archivo propio y filtros
st.sidebar.header("Configuración y Filtros")
archivo_usuario = st.sidebar.file_uploader("Cargar CSV propio (opcional)", type=["csv"])

if archivo_usuario is not None:
    df = pd.read_csv(archivo_usuario)
    st.sidebar.success("Archivo personalizado cargado.")
else:
    df = pd.read_csv("data_clean/dataset_navolato.csv")

anos_disponibles = sorted(df["ano"].unique())
ano_sel = st.sidebar.selectbox("Año de análisis", anos_disponibles, index=len(anos_disponibles) - 1)

localidades_disp = ["Todas"] + sorted(df["localidad"].unique().tolist())
loc_sel = st.sidebar.selectbox("Filtrar por localidad", localidades_disp)

df_filtrado = df[df["ano"] == ano_sel].copy()
if loc_sel != "Todas":
    df_filtrado = df_filtrado[df_filtrado["localidad"] == loc_sel]

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "1. Resumen General",
    "2. Mapa Interactivo",
    "3. Estadísticas de Natalidad",
    "4. Modelo ML y Predicción",
    "5. Descarga y Ética"
])

#Resumen general
with tab1:
    st.subheader(f"Panorama Demográfico — Año {ano_sel}")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Población Total Analizada", f"{df_filtrado['poblacion_total'].sum():,}")
    c2.metric("Mujeres (15-49 años)", f"{df_filtrado['poblacion_mujeres_15_49'].sum():,}")
    c3.metric("Nacimientos Registrados", f"{df_filtrado['nacimientos'].sum():,}")
    c4.metric("Índice Natalidad Promedio", f"{df_filtrado['indice_natalidad'].mean():.2f} ‰")

    st.markdown("---")
    col_g1, col_g2 = st.columns(2)
    with col_g1:
        top_df = df_filtrado.sort_values("indice_natalidad", ascending=True).tail(25)
        fig_bar = px.bar(
            top_df,
            x="indice_natalidad", y="localidad", color="tipo_zona",
            orientation="h", title="Índice de Natalidad por Localidad (Top 25, por mil hab.)",
            labels={"indice_natalidad": "Índice de Natalidad (‰)", "localidad": "Localidad", "tipo_zona": "Zona"}
        )
        fig_bar.update_xaxes(rangemode="tozero")
        st.plotly_chart(fig_bar, use_container_width=True)

    with col_g2:
        df_evol = df if loc_sel == "Todas" else df[df["localidad"] == loc_sel]
        evol_anual = df_evol.groupby("ano", as_index=False)[["nacimientos", "indice_natalidad"]].mean()
        fig_line = px.line(
            evol_anual, x="ano", y="indice_natalidad", markers=True,
            title="Evolución Histórica del Índice de Natalidad (2020–2025)",
            labels={"ano": "Año", "indice_natalidad": "Índice Promedio (‰)"}
        )
        fig_line.update_yaxes(rangemode="tozero")
        st.plotly_chart(fig_line, use_container_width=True)

#Mapa interactivo
with tab2:
    st.subheader("Mapa Geoestadístico de Navolato")
    col_ctrl, col_map = st.columns([1, 3])
    with col_ctrl:
        st.markdown("**Capas del Mapa**")
        ver_perimetro = st.checkbox("Perímetro Municipal", value=True)
        ver_calles = st.checkbox("Calles Principales", value=True)
        ver_rios = st.checkbox("Ríos y Canales", value=True)
        ver_puntos = st.checkbox("Localidades y Natalidad", value=True)
        estilo_mapa = st.selectbox("Estilo de mapa base", ["OpenStreetMap", "CartoDB positron"])

        st.markdown("---")
        st.markdown("**Leyenda de Natalidad**")
        st.markdown("🟢 **Baja:** ≤ 17.0 ‰")
        st.markdown("🟡 **Media:** 17.1 – 20.0 ‰")
        st.markdown("🔴 **Alta:** > 20.0 ‰")
        st.caption("El tamaño de cada círculo es proporcional al índice de natalidad de la localidad.")

    with col_map:
        m = folium.Map(location=[24.75, -107.69], zoom_start=11, tiles=estilo_mapa)

        if ver_perimetro:
            folium.GeoJson(
                perimetro, name="Perímetro Navolato",
                style_function=lambda x: {"fillColor": "#3388ff", "color": "#1d4ed8", "weight": 2, "fillOpacity": 0.08}
            ).add_to(m)

        if ver_calles:
            folium.GeoJson(
                calles, name="Calles Principales",
                style_function=lambda x: {"color": "#64748b", "weight": 1.5, "opacity": 0.7}
            ).add_to(m)

        if ver_rios:
            folium.GeoJson(
                rios, name="Ríos y Canales",
                style_function=lambda x: {"color": "#0284c7", "weight": 3, "opacity": 0.9}
            ).add_to(m)

        if ver_puntos:
            for _, row in df_filtrado.iterrows():
                color_punto = "#dc2626" if row["indice_natalidad"] > 20 else ("#f59e0b" if row["indice_natalidad"] > 17 else "#16a34a")
                popup_html = f"""
                <b>{row['localidad']}</b><br>
                Zona: {row['tipo_zona']}<br>
                Población: {row['poblacion_total']:,}<br>
                Nacimientos ({ano_sel}): {row['nacimientos']}<br>
                Índice Natalidad: <b>{row['indice_natalidad']} ‰</b><br>
                Distancia al río: {row['distancia_al_rio_km']} km
                """
                folium.CircleMarker(
                    location=[row["latitud"], row["longitud"]],
                    radius=max(6, row["indice_natalidad"] * 0.55),
                    color=color_punto, fill=True, fill_color=color_punto, fill_opacity=0.75,
                    popup=folium.Popup(popup_html, max_width=250)
                ).add_to(m)

        st_folium(m, width=950, height=550, returned_objects=[])

#Estadísticas
with tab3:
    st.subheader("Análisis Estadístico Descriptivo e Inferencial")

    st.markdown("**1. Estadísticas Descriptivas por Tipo de Zona (2020–2025)**")
    desc = df.groupby("tipo_zona")["indice_natalidad"].agg(
        Registros="count", Media="mean", Mediana="median", Desv_Est="std", Minimo="min", Maximo="max"
    ).round(2)
    st.dataframe(desc, use_container_width=True)

    col_e1, col_e2 = st.columns(2)
    with col_e1:
        st.markdown("**2. Matriz de Correlación de Pearson**")
        cols_num = ["poblacion_total", "poblacion_mujeres_15_49", "distancia_al_rio_km", "numero_calles", "acceso_servicios", "indice_natalidad"]
        corr = df[cols_num].corr().round(2)
        fig_corr = px.imshow(corr, text_auto=True, color_continuous_scale="RdBu_r", zmin=-1, zmax=1, title="Correlación entre Variables")
        st.plotly_chart(fig_corr, use_container_width=True)

    with col_e2:
        st.markdown("**3. Prueba Inferencial: Zona Urbana vs. Resto del Municipio**")
        urbana = df[df["tipo_zona"] == "urbana"]["indice_natalidad"]
        no_urbana = df[df["tipo_zona"] != "urbana"]["indice_natalidad"]
        t_stat, p_val = stats.ttest_ind(urbana, no_urbana, equal_var=False)

        fig_box = px.box(df, x="tipo_zona", y="indice_natalidad", color="tipo_zona", title="Distribución de Natalidad por Tipo de Zona")
        st.plotly_chart(fig_box, use_container_width=True)
        st.info(
            f"**Prueba t-Student (Welch):** t = {t_stat:.3f}, p-valor = {p_val:.4f}. " +
            ("Existe diferencia estadísticamente significativa (p < 0.05) entre la natalidad urbana y la rural/agrícola."
             if p_val < 0.05 else
             "No existe diferencia estadísticamente significativa (p ≥ 0.05) entre las zonas analizadas.")
        )

    st.markdown("**Interpretación Estadística:**")
    st.write(
        "El análisis descriptivo permite comparar la dispersión del índice de natalidad según la vocación territorial "
        "(urbana, agrícola, costera y rural). La matriz de correlación evalúa la relación lineal entre el índice de natalidad "
        "y los factores espaciales (cercanía a ríos/canales y densidad vial), mientras que la prueba t de Student contrasta si "
        "el entorno urbano presenta una tasa significativamente distinta frente a las localidades rurales y agrícolas."
    )

#Machine Learning
with tab4:
    st.subheader("Modelado Predictivo e Interpretabilidad (XAI)")
    st.write(
        "**Justificación del modelo:** Se compara una **Regresión Lineal** como modelo base frente a un **Random Forest Regressor** "
        "(150 árboles), seleccionado por su capacidad para capturar relaciones no lineales entre variables demográficas "
        "(mujeres en edad fértil) y variables espaciales (distancia al río, conectividad vial y tipo de zona)."
    )

    df_ml = pd.get_dummies(df, columns=["tipo_zona"], drop_first=False)
    features = [
        c for c in df_ml.columns
        if c in ["ano", "poblacion_total", "poblacion_mujeres_15_49", "distancia_al_rio_km", "numero_calles", "acceso_servicios"]
        or c.startswith("tipo_zona_")
    ]

    X = df_ml[features]
    y = df_ml["indice_natalidad"]

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.25, random_state=42)

    lr = LinearRegression().fit(X_train, y_train)
    rf = RandomForestRegressor(n_estimators=150, random_state=42).fit(X_train, y_train)

    pred_lr = lr.predict(X_test)
    pred_rf = rf.predict(X_test)

    col_m1, col_m2 = st.columns(2)
    with col_m1:
        st.markdown("**Modelo Base: Regresión Lineal**")
        st.write(f"- MAE (Error Absoluto Medio): `{mean_absolute_error(y_test, pred_lr):.3f}`")
        st.write(f"- RMSE (Raíz Error Cuadrático): `{np.sqrt(mean_squared_error(y_test, pred_lr)):.3f}`")
        st.write(f"- R² (Varianza Explicada): `{r2_score(y_test, pred_lr):.3f}`")

    with col_m2:
        st.markdown("**Modelo Principal: Random Forest Regressor**")
        st.write(f"- MAE (Error Absoluto Medio): `{mean_absolute_error(y_test, pred_rf):.3f}`")
        st.write(f"- RMSE (Raíz Error Cuadrático): `{np.sqrt(mean_squared_error(y_test, pred_rf)):.3f}`")
        st.write(f"- R² (Varianza Explicada): `{r2_score(y_test, pred_rf):.3f}`")

    col_v1, col_v2 = st.columns(2)
    with col_v1:
        fig_eval = px.scatter(
            x=y_test, y=pred_rf,
            labels={"x": "Índice Natalidad Real (‰)", "y": "Índice Natalidad Predicho (‰)"},
            title="Evaluación Visual: Reales vs. Predichos (RF)"
        )
        fig_eval.add_shape(type="line", x0=y.min(), y0=y.min(), x1=y.max(), y1=y.max(), line=dict(color="red", dash="dash"))
        st.plotly_chart(fig_eval, use_container_width=True)

    with col_v2:
        residuos = y_test - pred_rf
        fig_res = px.scatter(
            x=pred_rf, y=residuos,
            labels={"x": "Valor Predicho (‰)", "y": "Residuo (Real - Predicho)"},
            title="Gráfica de Residuos (Distribución del Error)"
        )
        fig_res.add_hline(y=0, line_dash="dash", line_color="red")
        st.plotly_chart(fig_res, use_container_width=True)

    importancia = pd.DataFrame({"Variable": features, "Importancia": rf.feature_importances_}).sort_values("Importancia", ascending=True)
    fig_imp = px.bar(
        importancia, x="Importancia", y="Variable", orientation="h",
        title="Interpretabilidad (XAI): Importancia de Variables en Random Forest"
    )
    st.plotly_chart(fig_imp, use_container_width=True)

    st.markdown("---")
    st.subheader("Simulador de Predicción con Nuevos Valores")
    s1, s2, s3, s4 = st.columns(4)
    in_ano = s1.number_input("Año a proyectar", min_value=2025, max_value=2035, value=2027)
    in_pob = s2.number_input("Población Total", min_value=250, max_value=50000, value=10000)
    in_muj = s3.number_input("Mujeres (15-49 años)", min_value=50, max_value=15000, value=2700)
    in_zona = s4.selectbox("Tipo de Zona", ["urbana", "agricola", "costera", "rural"])

    s5, s6, s7 = st.columns(3)
    in_rio = s5.slider("Distancia al río (km)", 0.1, 15.0, 2.5)
    in_calles = s6.slider("Número de calles cercanas", 1, 100, 25)
    in_serv = s7.slider("Acceso a servicios (1-10)", 1, 10, 7)

    entrada = pd.DataFrame(0, index=[0], columns=features)
    entrada["ano"] = in_ano
    entrada["poblacion_total"] = in_pob
    entrada["poblacion_mujeres_15_49"] = in_muj
    entrada["distancia_al_rio_km"] = in_rio
    entrada["numero_calles"] = in_calles
    entrada["acceso_servicios"] = in_serv
    if f"tipo_zona_{in_zona}" in entrada.columns:
        entrada[f"tipo_zona_{in_zona}"] = 1

    pred_usuario = rf.predict(entrada)[0]
    nac_estimados = int(round((pred_usuario / 1000) * in_pob))
    st.success(f"**Predicción para {in_ano}:** Índice de natalidad estimado de **{pred_usuario:.2f} ‰** (~**{nac_estimados} nacimientos** anuales).")

#Descarga y Etica
with tab5:
    st.subheader("Base de Datos de Salida y Resultados del Modelo")
    df_salida = df.copy()
    df_salida["natalidad_predicha"] = rf.predict(X).round(2)
    df_salida["error"] = (df_salida["indice_natalidad"] - df_salida["natalidad_predicha"]).round(2)
    df_salida["clasificacion"] = pd.qcut(df_salida["natalidad_predicha"], q=3, labels=["Baja", "Media", "Alta"])

    cols_finales = ["localidad", "ano", "tipo_zona", "poblacion_total", "nacimientos", "indice_natalidad", "natalidad_predicha", "error", "clasificacion"]
    df_export = df_salida[cols_finales].rename(columns={"indice_natalidad": "natalidad_real"})

    st.dataframe(df_export, use_container_width=True)

    csv_bytes = df_export.to_csv(index=False).encode("utf-8-sig")
    st.download_button(
        label="Descargar Base de Salida en CSV",
        data=csv_bytes,
        file_name="resultados_natalidad_navolato.csv",
        mime="text/csv"
    )

    st.markdown("---")
    st.subheader("Consideraciones de Ética, Privacidad y Visualización Responsable")
    st.info(
        "- **Privacidad y protección de datos:** Todos los registros provienen de fuentes públicas oficiales (Censo de Población y Vivienda 2020 y Estadística de Nacimientos Registrados del INEGI) agregados a nivel localidad. No se exponen datos personales ni identificables de individuos.\n"
        "- **Visualización responsable:** Las escalas numéricas inician en cero en los gráficos de evolución y comparación para evitar distorsiones visuales, y las paletas de color mantienen contraste claro para su lectura."
    )