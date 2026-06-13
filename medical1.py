import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import os
import openpyxl
#configuracion de la pagina
#===
# Dashboard Interactivo - Agendamiento HRM
# Hospital Regional de Moniquirá

st.set_page_config(
    page_title="Dashboard Interactivo - Agendamiento HRM",
    page_icon="📊",
    layout="wide"
)
# --- Carga de datos ---
MESES_ORDEN = ["ene","feb","mar","abr","may","jun","jul","ago","sep","oct","nov","dic"]

# Encabezado
st.title("📊 Dashboard Interactivo - Agendamiento HRM")
st.caption("Análisis detallado del agendamiento en el Hospital Regional de Moniquirá")

st.markdown("---")


#cargar archivo excel
archivo= st.file_uploader("📂Cargar archivo Excel", type=["xlsx"])
if archivo is None:
    st.warning("Por favor, sube el archivo para continuar.")
    st.stop()


@st.cache_data
def cargar_datos(archivo):  
    df = pd.read_excel(archivo)
    df.columns = df.columns.str.strip()
    df["Mes"] = pd.Categorical(df["Mes"], categories=MESES_ORDEN, ordered=True)
    # Calcular porcentajes por fila
    df["% Cumplimiento"]  = (df["Cumplida"]    / df["Total general"] * 100).round(2)
    df["% Cancelación"]   = (df["Cancelada"]   / df["Total general"] * 100).round(2)
    df["% Incumplimiento"]= (df["Incumplida"]  / df["Total general"] * 100).round(2)
    return df

df = cargar_datos(archivo)



# Mostrar el DataFrame
st.subheader("Datos cargados")
st.dataframe(df)


#cargar KPIs

total_general = df["Total general"].sum() / df["Total general"].sum() * 100
total_cumplida = df["Cumplida"].sum() / df["Total general"].sum() * 100
total_cancelada = df["Cancelada"].sum() / df["Total general"].sum() * 100
total_incumplida = df["Incumplida"].sum() / df["Total general"].sum() * 100

st.title("indicadores de porcentaje -agendamiento HRM")
st.caption("Cumplimiento, cancelación e Incumplimiento en porcentaje")
st.markdown("---")

k1, k2, k3, k4 = st.columns(4)
k1.metric("Total General", f"{total_general:.2f}%")
k2.metric("Total Cumplida", f"{total_cumplida:.2f}%")
k3.metric("Total Cancelada", f"{total_cancelada:.2f}%") 
k4.metric("Total Incumplida", f"{total_incumplida:.2f}%") 
st.markdown("---")

c1, c2, c3, c4 = st.columns(4)
c1.metric("Total citas", f"{df['Total general'].sum():,}")
c2.metric("Total cumplidas", f"{df['Cumplida'].sum():,}")
c3.metric("Total canceladas", f"{df['Cancelada'].sum():,}") 
c4.metric("Total incumplidas", f"{df['Incumplida'].sum():,}")
st.markdown("---")

# Gráfico 1 — Gauge (medidor) por cada indicador
st.subheader("📈 Indicadores de Porcentaje")

def gauge_chart(value, title, color):
    fig = go.Figure(go.Indicator(
        mode="gauge+number",

        value=round(value, 1),
        title={"text": title},
        gauge={
            "axis": {"range": [0, 100]},
            "bar": {"color": color},
            "bgcolor": "lightgray"
        },
        number={"suffix": "%"}
    ))
    fig.update_layout(height=250, margin={"t": 30, "b": 0, "l": 0, "r": 0})
    return fig

g1, g2, g3, g4 = st.columns(4)
g1.plotly_chart(gauge_chart(total_general, "Total General", "green"), use_container_width=True)
g2.plotly_chart(gauge_chart(total_cumplida, "Total Cumplida", "blue"), use_container_width=True)
g3.plotly_chart(gauge_chart(total_cancelada, "Total Cancelada", "orange"), use_container_width=True)
g4.plotly_chart(gauge_chart(total_incumplida, "Total Incumplida", "red"), use_container_width=True)
st.markdown("---")

#Gráfico 2 — Barras apiladas por mes
st.subheader("📊 Tendencia Mensual de Porcentajes")
tendencia= df.groupby(['Año','Mes'], observed=True)[["Cumplida","Cancelada","Incumplida","Total general"]].sum().reset_index()

tendencia=tendencia.sort_values(by=["Año","Mes"])
tendencia['Etiqueta'] = tendencia['Año'].astype(str) + "-" + tendencia['Mes'].astype(str)
tendencia["Cumplimiento"]= (tendencia["Cumplida"] / tendencia["Total general"] * 100).round(1)
tendencia["Cancelación"]= (tendencia["Cancelada"] / tendencia["Total general"] * 100).round(1)
tendencia["Incumplimiento"]= (tendencia["Incumplida"] / tendencia["Total general"] * 100).round(1)

fig_linea = go.Figure()
colores = {"Cumplimiento": "blue", "Cancelación": "orange", "Incumplimiento": "red"}
for col, color in colores.items():
    fig_linea.add_trace(
        go.Scatter(
            x=tendencia["Etiqueta"],
            y=tendencia[col],
            mode="lines+markers",
            name=col,
            line=dict(color=color, width=2),
            marker=dict(size=6),
            hovertemplate="%{x}<br>" + col + ": %{y:.1f}%<extra></extra>"
        )
    )

fig_linea.update_layout(
    xaxis_title="Periodo",
    yaxis_title="Porcentaje",
    height=450,
    legend_title_text="Indicador",
    margin={"t": 30, "b": 40, "l": 40, "r": 20}
)

st.plotly_chart(fig_linea, use_container_width=True)
st.markdown("---")

# =============================================================
# Grafico 3- Barras apiladas al 100% por especialidad 
# =============================================================

st.subheader("🏥 Porcentaje por Especialidad (Top 15)")

por_esp = df.groupby('Especialidad')[['Cumplida','Cancelada','Incumplida','Total general']].sum().reset_index().head(15)
por_esp['Cumplimiento']  = (por_esp['Cumplida'] / por_esp['Total general'] * 100).round(1)
por_esp['Cancelación']   = (por_esp['Cancelada'] / por_esp['Total general'] * 100).round(1)
por_esp['Incumplimiento']= (por_esp['Incumplida'] / por_esp['Total general'] * 100).round(1)

fig_bar = go.Figure()
for col, color in colores.items():
    fig_bar.add_trace(
        go.Bar(
            x=por_esp['Especialidad'],
            y=por_esp[col],
            name=col,
            marker_color=color,
            hovertemplate="%{x}<br>" + col + ": %{y:.1f}%<extra></extra>"
        )
    )
fig_bar.update_layout(
    xaxis_title="Especialidad",
    yaxis_title="Porcentaje",
    height=450,
    legend_title_text="Indicador",
    margin={"t": 30, "b": 40, "l": 40, "r": 20}
)
st.plotly_chart(fig_bar, use_container_width=True)
st.markdown("---")

# =============================================================
# Gráfico 4 — Mapa resumen: Especialidad vs Mes
#Tabla resumen Descargable

st.subheader("📅 Mapa resumen: Especialidad vs Mes")

tabla_resumen = df.groupby(['Especialidad', 'Mes'], observed=True)[['Cumplida','Cancelada','Incumplida']].sum().reset_index()

tabla_resumen['Total general'] = tabla_resumen[['Cumplida', 'Cancelada', 'Incumplida']].sum(axis=1)
tabla_resumen['% Cumplimiento'] = (tabla_resumen['Cumplida'] / tabla_resumen['Total general'] * 100).round(1)
tabla_resumen['% Cancelación'] = (tabla_resumen['Cancelada'] / tabla_resumen['Total general'] * 100).round(1)
tabla_resumen['% Incumplimiento'] = (tabla_resumen['Incumplida'] / tabla_resumen['Total general'] * 100).round(1)

column_config = {
    '% Cumplimiento': st.column_config.ProgressColumn(
        "% Cumplimiento",
        format="%.1f%%",
        min_value=0,
        max_value=100,
    ),
    '% Cancelación': st.column_config.ProgressColumn(
        "% Cancelación",
        format="%.1f%%",
        min_value=0,
        max_value=100,
    ),
    '% Incumplimiento': st.column_config.ProgressColumn(
        "% Incumplimiento",
        format="%.1f%%",
        min_value=0,
        max_value=100,
    ),
}

st.dataframe(tabla_resumen, column_config=column_config, use_container_width=True)


json_data = tabla_resumen.to_json(orient="records", indent=2).encode('utf-8')
st.download_button(
    label="📥 Descargar tabla resumen",
    data=json_data,
    file_name="tabla_resumen.json",
    mime="application/json  "


)

# También permitir descarga en CSV
csv_data = tabla_resumen.to_csv(index=False).encode('utf-8')
st.download_button(
    label="📥 Descargar tabla resumen (CSV)",
    data=csv_data,
    file_name="tabla_resumen.csv",
    mime="text/csv"
)

