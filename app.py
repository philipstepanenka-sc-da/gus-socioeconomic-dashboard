import json
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(
    page_title="Poland Regional Socioeconomic Dashboard",
    layout="wide"
)

def normalize_powiat_name(name: str) -> str:
    """Приводит названия повятов из GUS (en) и GeoJSON (pl) к единому ключу для карты."""
    s = name.strip().lower()
    s = s.replace(" since 2013", "").replace(" to 2002", "")
    s = s.replace("city with powiat status capital city ", "powiat ")
    s = s.replace("city with powiat status ", "powiat ")
    s = s.replace("powiat m. st. ", "powiat ")
    s = s.replace("powiat m. ", "powiat ")
    if s == "powiat karkonoski":
        s = "powiat jeleniogórski"
    return s

@st.cache_data
def load_data() -> pd.DataFrame:
    df = pd.read_csv("data/gus_powiats.csv")
    df = df.sort_values(["unit_id", "year"]).reset_index(drop=True)
    # Если за самый последний год (например, 2025) GUS еще не опубликовал плотность населения,
    # подтягиваем последнее известное значение по этому повяту, чтобы на карте не было белых пятен
    df["pop_density_km2"] = df.groupby("unit_id")["pop_density_km2"].ffill()
    df["powiat_key"] = df["region_name"].apply(normalize_powiat_name)
    return df

@st.cache_data
def load_geojsons():
    with open("data/poland_voivodeships.geojson", "r", encoding="utf-8") as f:
        voiv_geo = json.load(f)
    with open("data/poland_powiats.geojson", "r", encoding="utf-8") as f:
        powiat_geo = json.load(f)
    for feature in powiat_geo["features"]:
        raw_name = feature["properties"].get("nazwa", "")
        feature["properties"]["norm_name"] = normalize_powiat_name(raw_name)
    return voiv_geo, powiat_geo

df = load_data()
voiv_geojson, powiat_geojson = load_geojsons()

METRICS = {
    "Relative Gross Wage (Poland = 100%)": "relative_wage_pct",
    "Average Gross Wage (PLN)": "avg_wage_pln",
    "Net Migration (per 1,000 pop.)": "net_migration_per_1k",
    "Population Density (person/km²)": "pop_density_km2"
}

st.title("Socioeconomic Dynamics of Polish Powiats (GUS BDL)")
st.markdown("Interactive exploration of wages, net migration, and population density across Polish counties (2002–2025).")

# Боковая панель
st.sidebar.header("Filters")

available_years = sorted(df["year"].unique(), reverse=True)
selected_year = st.sidebar.selectbox("Select Year", available_years, index=0)

voivodeships = ["All Poland"] + sorted(df["voivodeship"].unique().tolist())
selected_voivodeship = st.sidebar.selectbox("Select Voivodeship", voivodeships, index=0)

filtered_df = df[df["year"] == selected_year].copy()
if selected_voivodeship != "All Poland":
    filtered_df = filtered_df[filtered_df["voivodeship"] == selected_voivodeship]

# KPI карточки
col1, col2, col3 = st.columns(3)
col1.metric("Mean Gross Wage (PLN)", f"{filtered_df['avg_wage_pln'].mean():,.2f} PLN")
col2.metric("Mean Net Migration (per 1k)", f"{filtered_df['net_migration_per_1k'].mean():+.2f}")
col3.metric("Powiats in Selection", f"{len(filtered_df)}")

st.divider()

# Создаем 4 вкладки
tab1, tab2, tab3, tab4 = st.tabs([
    "Regional Map",
    "Correlation & Scatter Analysis",
    "Historical Trends (2002–2025)",
    "Regional Rankings & Data"
])

# --- ВКЛАДКА 1: Интерактивная карта (Воеводства / Повяты) ---
with tab1:
    m_col1, m_col2, m_col3 = st.columns([1.2, 1.8, 1.2])
    map_level = m_col1.radio(
        "Administrative Level",
        ["Powiats (380 counties)", "Voivodeships (16 regions)"],
        horizontal=True
    )
    map_metric_label = m_col2.selectbox("Select Indicator for Map", list(METRICS.keys()), index=1)
    scale_mode = m_col3.radio(
        "Color Scale Range",
        ["Robust (5th–95th pct)", "Full Min–Max"],
        horizontal=True
    )
    map_col = METRICS[map_metric_label]

    if map_level == "Voivodeships (16 regions)":
        year_df = df[df["year"] == selected_year].copy()
        voiv_agg = (
            year_df.groupby("voivodeship", as_index=False)[map_col]
            .mean()
            .round(2)
        )
        voiv_agg["voiv_lower"] = voiv_agg["voivodeship"].str.lower()

        color_range = None
        if scale_mode == "Robust (5th–95th pct)":
            color_range = [voiv_agg[map_col].quantile(0.05), voiv_agg[map_col].quantile(0.95)]

        fig_map = px.choropleth(
            voiv_agg,
            geojson=voiv_geojson,
            locations="voiv_lower",
            featureidkey="properties.nazwa",
            color=map_col,
            range_color=color_range,
            hover_name="voivodeship",
            color_continuous_scale="Viridis",
            labels={map_col: map_metric_label, "voiv_lower": "Voivodeship"},
            height=600
        )
    else:
        map_df = filtered_df.dropna(subset=[map_col]).copy()
        color_range = None
        if scale_mode == "Robust (5th–95th pct)" and len(map_df) > 5:
            color_range = [map_df[map_col].quantile(0.05), map_df[map_col].quantile(0.95)]

        fig_map = px.choropleth(
            map_df,
            geojson=powiat_geojson,
            locations="powiat_key",
            featureidkey="properties.norm_name",
            color=map_col,
            range_color=color_range,
            hover_name="region_name",
            hover_data={"voivodeship": True, map_col: ":.2f", "powiat_key": False},
            color_continuous_scale="Viridis",
            labels={map_col: map_metric_label, "voivodeship": "Voivodeship"},
            height=600
        )

    fig_map.update_geos(fitbounds="locations", visible=False)
    fig_map.update_layout(margin={"r": 0, "t": 10, "l": 0, "b": 0})
    st.plotly_chart(fig_map, width="stretch")

# --- ВКЛАДКА 2: Корреляции и Scatter Plot ---
with tab2:
    c1, c2 = st.columns(2)
    x_label = c1.selectbox("X-Axis Indicator", list(METRICS.keys()), index=0)
    y_label = c2.selectbox("Y-Axis Indicator", list(METRICS.keys()), index=2)

    x_col = METRICS[x_label]
    y_col = METRICS[y_label]

    plot_df = filtered_df.dropna(subset=[x_col, y_col, "pop_density_km2"])

    pearson_r = plot_df[x_col].corr(plot_df[y_col], method="pearson")
    spearman_r = plot_df[x_col].corr(plot_df[y_col], method="spearman")

    m1, m2 = st.columns(2)
    m1.info(f"**Pearson Correlation (linear):** r = {pearson_r:.3f}")
    m2.info(f"**Spearman Correlation (rank):** ρ = {spearman_r:.3f}")

    fig_scatter = px.scatter(
        plot_df,
        x=x_col,
        y=y_col,
        size="pop_density_km2",
        color="voivodeship",
        hover_name="region_name",
        trendline="ols",
        trendline_scope="overall",
        labels={x_col: x_label, y_col: y_label, "voivodeship": "Voivodeship"},
        height=550
    )
    st.plotly_chart(fig_scatter, width="stretch")

# --- ВКЛАДКА 3: Динамика во времени ---
with tab3:
    st.subheader("Compare Powiats Over Time")
    metric_trend_label = st.selectbox("Select Indicator for Trend", list(METRICS.keys()), index=1)
    metric_trend_col = METRICS[metric_trend_label]

    all_regions = sorted(df["region_name"].unique().tolist())
    default_regions = [r for r in ["City with powiat status Kraków", "City with powiat status Warszawa", "City with powiat status Wrocław"] if r in all_regions]

    selected_regions = st.multiselect(
        "Choose Powiats to Compare",
        options=all_regions,
        default=default_regions
    )

    if selected_regions:
        trend_df = df[df["region_name"].isin(selected_regions)].dropna(subset=[metric_trend_col])
        fig_line = px.line(
            trend_df,
            x="year",
            y=metric_trend_col,
            color="region_name",
            markers=True,
            labels={"year": "Year", metric_trend_col: metric_trend_label, "region_name": "Powiat"},
            height=500
        )
        st.plotly_chart(fig_line, width="stretch")
    else:
        st.warning("Please select at least one powiat to display the trend.")

# --- ВКЛАДКА 4: Рейтинги и таблица ---
with tab4:
    rank_metric_label = st.selectbox("Rank Powiats By", list(METRICS.keys()), index=1)
    rank_col = METRICS[rank_metric_label]

    ranked_df = filtered_df.dropna(subset=[rank_col]).sort_values(by=rank_col, ascending=False)

    left_col, right_col = st.columns(2)
    with left_col:
        st.markdown("**Top 10 Highest**")
        st.dataframe(ranked_df[["region_name", "voivodeship", rank_col]].head(10), hide_index=True, width="stretch")

    with right_col:
        st.markdown("**Bottom 10 Lowest**")
        st.dataframe(ranked_df[["region_name", "voivodeship", rank_col]].tail(10), hide_index=True, width="stretch")

    csv_data = filtered_df.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="Download Filtered Data (CSV)",
        data=csv_data,
        file_name=f"gus_powiats_{selected_year}.csv",
        mime="text/csv"
    )