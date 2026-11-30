from pathlib import Path

import geopandas as gpd
import pandas as pd
import plotly.express as px
import streamlit as st

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Hamilton County Census Tract Map",
    page_icon="🗺️",
    layout="wide"
)

# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

PROJECT_DIR = Path(__file__).resolve().parents[1]

DATA_PATH = (
    PROJECT_DIR
    / "data"
    / "processed"
    / "acs_2024"
    / "hamilton_tract_map_data.geojson"
)

@st.cache_data
def load_data():
    gdf = gpd.read_file(DATA_PATH)
    gdf["GEOID"] = gdf["GEOID"].astype(str)
    return gdf

tracts = load_data()

# --------------------------------------------------
# PAGE TITLE
# --------------------------------------------------

st.title("Hamilton County: Demographic Disparities by Census Tract")

st.markdown(
    """
    Explore differences in population, poverty, and housing
    across Hamilton County's 87 census tracts.

    Data source: 2024 American Community Survey (ACS) 5-Year Estimates.
    """
)

st.divider()

# --------------------------------------------------
# MAP CONTROLS
# --------------------------------------------------

col1, col2 = st.columns(2)

with col1:
    indicator = st.selectbox(
        "Select an indicator",
        [
            "Population",
            "Poverty Rate",
            "Homeownership Rate",
            "Renter Rate"
        ]
    )

with col2:
    race = st.selectbox(
        "Select population group",
        ["Black", "White"]
    )

# Select the appropriate dataset column
column_lookup = {
    ("Population", "Black"): "Black Population",
    ("Population", "White"): "White Population",
    ("Poverty Rate", "Black"): "Black Poverty Rate",
    ("Poverty Rate", "White"): "White Poverty Rate",
    ("Homeownership Rate", "Black"): "Black Homeownership Rate",
    ("Homeownership Rate", "White"): "White Homeownership Rate",
    ("Renter Rate", "Black"): "Black Renter Rate",
    ("Renter Rate", "White"): "White Renter Rate"
}

selected_column = column_lookup[(indicator, race)]

# --------------------------------------------------
# PREPARE MAP DATA
# --------------------------------------------------

map_data = tracts.copy()

map_data[selected_column] = pd.to_numeric(
    map_data[selected_column],
    errors="coerce"
)

map_data = map_data.dropna(subset=[selected_column])

# --------------------------------------------------
# CREATE INTERACTIVE MAP
# --------------------------------------------------

geojson = tracts.__geo_interface__

fig = px.choropleth_map(
    map_data,
    geojson=geojson,
    locations="GEOID",
    featureidkey="properties.GEOID",
    color=selected_column,
    color_continuous_scale="Reds",
    map_style="carto-positron",
    zoom=9,
    center={
        "lat": 35.0456,
        "lon": -85.3097
    },
    opacity=0.75,
    hover_name="NAME",
    hover_data={
        "GEOID": True,
        selected_column: ":.2f",
    },
    labels={
        selected_column: indicator
    }
)

fig.update_layout(
    title=f"{race} {indicator} by Census Tract",
    height=650,
    margin={"r": 0, "t": 50, "l": 0, "b": 0},
    paper_bgcolor="#111111",
    font_color="white",
    coloraxis_colorbar={
        "title": indicator
    }
)

st.plotly_chart(
    fig,
    use_container_width=True
)

# --------------------------------------------------
# SUMMARY STATISTICS
# --------------------------------------------------

st.subheader("Countywide Tract Summary")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "Census Tracts",
        len(tracts)
    )

with col2:
    st.metric(
        "Average Across Tracts",
        f"{map_data[selected_column].mean():,.2f}"
    )

with col3:
    st.metric(
        "Highest Tract Value",
        f"{map_data[selected_column].max():,.2f}"
    )

st.caption(
    "Note: These are unweighted averages and maximum values "
    "across census tracts, not countywide population-weighted rates. "
    "ACS estimates are subject to sampling error."
)

# --------------------------------------------------
# DATA TABLE
# --------------------------------------------------

with st.expander("View census tract data"):
    display_columns = [
        "NAME",
        "GEOID",
        "Black Population",
        "White Population",
        "Black Poverty Rate",
        "White Poverty Rate",
        "Black Homeownership Rate",
        "White Homeownership Rate",
        "Black Renter Rate",
        "White Renter Rate"
    ]

    st.dataframe(
        tracts[display_columns],
        use_container_width=True,
        hide_index=True
    )