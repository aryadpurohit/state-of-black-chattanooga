
from pathlib import Path

import geopandas as gpd
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="State of Black Chattanooga",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

PROJECT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_DIR / "data" / "processed"
ACS_DIR = DATA_DIR / "acs_2024"
DOCS_DIR = PROJECT_DIR / "docs"

RED = "#E12B32"
WHITE = "#F5F5F5"
MUTED = "#B7B7B7"
PANEL = "#1C1C1C"
GRID = "#424242"
BLACK = "#101010"

# ============================================================
# STYLING
# ============================================================

st.markdown("""
<style>
.stApp {
    background-color: #101010;
}

.block-container {
    padding-top: 1.5rem;
    padding-bottom: 3rem;
    max-width: 1500px;
}

h1, h2, h3 {
    letter-spacing: -0.025em;
}

div[data-testid="stMetric"] {
    background: #1C1C1C;
    border-left: 3px solid #E12B32;
    padding: 15px 17px;
    border-radius: 5px;
}

div[data-testid="stMetricLabel"] {
    color: #B7B7B7;
}

.eyebrow {
    color: #E12B32;
    letter-spacing: 2px;
    font-size: 11px;
    font-weight: 800;
}

.hero {
    background: linear-gradient(115deg, #252525, #111111);
    border-left: 6px solid #E12B32;
    padding: 28px 30px;
    margin-bottom: 18px;
    border-radius: 3px;
}

.hero h1 {
    color: #F5F5F5;
    font-size: 36px;
    margin: 8px 0;
}

.hero p {
    color: #D0D0D0;
    font-size: 16px;
    line-height: 1.6;
}

.insight {
    background: #1C1C1C;
    border-left: 4px solid #E12B32;
    padding: 15px 18px;
    margin: 12px 0;
    line-height: 1.65;
}

.small-note {
    color: #B7B7B7;
    font-size: 12px;
}

section[data-testid="stSidebar"] {
    background-color: #171717;
}

div[data-testid="stDataFrame"] {
    border: 1px solid #424242;
    border-radius: 5px;
}
</style>
""", unsafe_allow_html=True)


# ============================================================
# DATA LOADING
# ============================================================

@st.cache_data
def load_csv(filename):
    path = DATA_DIR / filename

    if not path.exists():
        return None

    return pd.read_csv(path)


@st.cache_data
def load_geojson():
    path = ACS_DIR / "hamilton_tract_map_data.geojson"

    if not path.exists():
        return None

    gdf = gpd.read_file(path)
    gdf["GEOID"] = gdf["GEOID"].astype(str).str.zfill(11)

    return gdf


@st.cache_data
def load_markdown(filename):
    path = DOCS_DIR / filename

    if not path.exists():
        return None

    return path.read_text(encoding="utf-8")


neighborhoods = load_csv("final_neighborhood_research_dataset_clean.csv")
uncertainty = load_csv("acs_uncertainty_validation.csv")
six_neighborhoods = load_csv("six_neighborhood_comparison.csv")
changes = load_csv("acs_changes_over_time.csv")
economics_components = load_csv("economics_components.csv")
economics_index = load_csv("economics_index.csv")
tracts = load_geojson()


def require_data(data, name):
    if data is None:
        st.error(
            f"Could not find {name}. "
            "Check the data/processed directory."
        )
        st.stop()


def polish(fig, height=400):
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color=WHITE, family="Arial"),
        height=height,
        margin=dict(l=20, r=25, t=65, b=35),
        title=dict(
            x=0,
            xanchor="left",
            font=dict(size=18)
        ),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="left",
            x=0
        ),
        hoverlabel=dict(
            bgcolor="#222222",
            font_color=WHITE
        )
    )

    fig.update_xaxes(gridcolor=GRID, zerolinecolor=GRID)
    fig.update_yaxes(gridcolor=GRID, zerolinecolor=GRID)

    return fig


def section_heading(number, title, description=None):
    st.markdown(
        f'<div class="eyebrow">{number}</div>',
        unsafe_allow_html=True
    )
    st.header(title)

    if description:
        st.write(description)


def download_csv(data, filename, label="Download CSV"):
    st.download_button(
        label,
        data=data.to_csv(index=False).encode("utf-8"),
        file_name=filename,
        mime="text/csv"
    )


# ============================================================
# SIDEBAR NAVIGATION
# ============================================================

with st.sidebar:

    st.markdown(
        '<div class="eyebrow">COMMUNITY DATA & RESEARCH</div>',
        unsafe_allow_html=True
    )

    st.title("STATE OF BLACK CHATTANOOGA")

    st.markdown("---")

    page = st.radio(
        "NAVIGATION",
        [
            "Overview",
            "Housing & Wealth",
            "Education",
            "Neighborhoods",
            "Research Findings",
            "Publications"
        ],
        label_visibility="collapsed"
    )

    st.markdown("---")

    st.caption(
        "Research geography: Hamilton County, Tennessee"
    )

    st.caption(
        "Sources: U.S. Census Bureau and "
        "State of Black Chattanooga reports."
    )


# ============================================================
# HERO
# ============================================================

st.markdown("""
<div class="hero">
    <div class="eyebrow">
        COMMUNITY DATA • CHATTANOOGA, TENNESSEE
    </div>
    <h1>STATE OF BLACK CHATTANOOGA</h1>
    <p>
        Exploring economic opportunity, educational outcomes,
        and neighborhood disparities through community data.
    </p>
</div>
""", unsafe_allow_html=True)


# ============================================================
# PAGE 1: OVERVIEW
# ============================================================

if page == "Overview":

    require_data(economics_index, "economics_index.csv")
    require_data(economics_components, "economics_components.csv")

    section_heading(
        "01 / THE BIG PICTURE",
        "Understanding the state of opportunity",
        "Explore selected findings from the State of Black "
        "Chattanooga reports and the economic indicators "
        "that contribute to the overall parity index."
    )

    st.caption(
        "Report index values are parity scores, not percentages "
        "of residents experiencing a particular outcome."
    )

    latest_index = economics_index.sort_values("year").iloc[-1]

    index_fig = px.line(
        economics_index,
        x="year",
        y="economics_index",
        markers=True,
        title="Economics Index Over Time"
    )

    index_fig.update_traces(
        line_color=RED,
        line_width=4,
        marker_size=11
    )

    index_fig.update_yaxes(
        range=[0, 100],
        title="Parity score",
        ticksuffix="%"
    )

    index_fig.update_xaxes(title="Report year")

    left, right = st.columns([1.4, 1])

    with left:
        st.plotly_chart(
            polish(index_fig, 380),
            use_container_width=True
        )

    with right:
        fig = go.Figure(
            go.Indicator(
                mode="gauge+number",
                value=float(latest_index["economics_index"]),
                number={
                    "suffix": "%",
                    "font": {"color": WHITE, "size": 36}
                },
                title={
                    "text": f"Economics Index — {int(latest_index['year'])}",
                    "font": {"color": WHITE}
                },
                gauge={
                    "axis": {
                        "range": [0, 100],
                        "tickcolor": WHITE
                    },
                    "bar": {"color": RED},
                    "bgcolor": PANEL,
                    "steps": [
                        {"range": [0, 50], "color": "#292929"},
                        {"range": [50, 100], "color": "#3A3A3A"}
                    ]
                }
            )
        )

        st.plotly_chart(
            polish(fig, 380),
            use_container_width=True
        )

    st.markdown("---")

    st.subheader("What contributes to economic parity?")

    component_fig = px.line(
        economics_components,
        x="year",
        y="value",
        color="indicator",
        markers=True,
        title="Economic Component Trends",
        color_discrete_sequence=[
            RED, "#F2B66D", "#D9D9D9", "#888888"
        ]
    )

    component_fig.update_yaxes(
        range=[0, 100],
        title="Parity score",
        ticksuffix="%"
    )

    st.plotly_chart(
        polish(component_fig, 400),
        use_container_width=True
    )

    st.dataframe(
        economics_components,
        hide_index=True,
        use_container_width=True
    )

    st.markdown("""
    <div class="insight">
        <b>How to interpret these scores</b><br>
        A parity score summarizes differences across an indicator.
        A score of 100 represents parity. It should not be confused
        with an actual poverty rate, graduation rate, or
        homeownership rate.
    </div>
    """, unsafe_allow_html=True)

    st.markdown("### Explore the research")

    a, b, c = st.columns(3)

    a.metric(
        "Common Census Tracts",
        "77",
        "Consistent geography across three periods"
    )

    b.metric(
        "Neighborhoods",
        "6",
        "Selected for detailed comparison"
    )

    c.metric(
        "ACS Reporting Periods",
        "3",
        "2010, 2019, and 2024"
    )


# ============================================================
# PAGE 2: HOUSING & WEALTH
# ============================================================

elif page == "Housing & Wealth":

    require_data(uncertainty, "acs_uncertainty_validation.csv")
    require_data(neighborhoods, "final_neighborhood_research_dataset_clean.csv")

    section_heading(
        "02 / HOUSING & WEALTH",
        "Housing, economic stability, and opportunity",
        "Examine poverty and homeownership disparities "
        "using American Community Survey estimates."
    )

    selected_period = st.selectbox(
        "Select ACS reporting period",
        [2010, 2019, 2024],
        index=2,
        key="housing_period"
    )

    poverty_col_black = f"{selected_period} Black Poverty Rate"
    poverty_col_white = f"{selected_period} White Poverty Rate"

    ownership_col_black = f"{selected_period} Black Homeownership Rate"
    ownership_col_white = f"{selected_period} White Homeownership Rate"

    poverty_gap_col = f"{selected_period} Poverty Gap (pp)"
    ownership_gap_col = f"{selected_period} Homeownership Gap (pp)"

    black_poverty = uncertainty[poverty_col_black].mean()
    white_poverty = uncertainty[poverty_col_white].mean()

    black_ownership = uncertainty[ownership_col_black].mean()
    white_ownership = uncertainty[ownership_col_white].mean()

    # These are unweighted tract averages, not countywide rates.

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Black Poverty Rate", f"{black_poverty:.1f}%")
    c2.metric("White Poverty Rate", f"{white_poverty:.1f}%")
    c3.metric("Black Homeownership", f"{black_ownership:.1f}%")
    c4.metric("White Homeownership", f"{white_ownership:.1f}%")

    st.caption(
        "These are unweighted averages of the 77 common tract rates. "
        "They are not countywide population-weighted estimates."
    )

    st.markdown("---")

    st.subheader("Poverty and homeownership comparisons")

    measure = st.radio(
        "Choose an indicator",
        ["Poverty Rate", "Homeownership Rate"],
        horizontal=True
    )

    if measure == "Poverty Rate":
        black_col = poverty_col_black
        white_col = poverty_col_white
        gap_col = poverty_gap_col
    else:
        black_col = ownership_col_black
        white_col = ownership_col_white
        gap_col = ownership_gap_col

    comparison = pd.DataFrame({
        "Group": ["Black", "White"],
        "Rate": [
            uncertainty[black_col].mean(),
            uncertainty[white_col].mean()
        ]
    })

    fig = px.bar(
        comparison,
        x="Group",
        y="Rate",
        color="Group",
        text="Rate",
        color_discrete_map={
            "Black": RED,
            "White": "#BDBDBD"
        },
        title=f"Average Tract {measure} — {selected_period}"
    )

    fig.update_traces(
        texttemplate="%{text:.1f}%",
        textposition="outside"
    )

    fig.update_yaxes(
        range=[0, 100],
        ticksuffix="%"
    )

    st.plotly_chart(
        polish(fig, 380),
        use_container_width=True
    )

    gap_average = uncertainty[gap_col].mean()

    st.metric(
        f"Average {measure} Gap",
        f"{gap_average:.2f} percentage points"
    )

    st.markdown("---")

    st.subheader("Six-neighborhood comparison")

    selected_neighborhood = st.selectbox(
        "Choose a neighborhood",
        sorted(neighborhoods["Neighborhood"].unique()),
        key="housing_neighborhood"
    )

    neighborhood_data = neighborhoods[
        neighborhoods["Neighborhood"] == selected_neighborhood
    ].copy()

    fig = go.Figure()

    fig.add_trace(
        go.Scatter(
            x=neighborhood_data["ACS Period"],
            y=neighborhood_data["Black Poverty Rate (%)"],
            mode="lines+markers",
            name="Black poverty",
            line=dict(color=RED, width=3)
        )
    )

    fig.add_trace(
        go.Scatter(
            x=neighborhood_data["ACS Period"],
            y=neighborhood_data["White Poverty Rate (%)"],
            mode="lines+markers",
            name="White poverty",
            line=dict(color="#D9D9D9", width=3)
        )
    )

    fig.update_layout(
        title=f"Poverty Trends — {selected_neighborhood}",
        xaxis_title="ACS reporting period",
        yaxis_title="Poverty rate (%)"
    )

    fig.update_yaxes(range=[0, 100])

    st.plotly_chart(
        polish(fig, 390),
        use_container_width=True
    )

    st.dataframe(
        neighborhood_data[
            [
                "ACS Period",
                "Black Poverty Rate (%)",
                "White Poverty Rate (%)",
                "Poverty Gap (pp)",
                "Poverty Gap Assessment",
                "Black Homeownership Rate (%)",
                "White Homeownership Rate (%)",
                "Homeownership Gap (pp)",
                "Homeownership Gap Assessment"
            ]
        ],
        hide_index=True,
        use_container_width=True
    )

    st.caption(
        "Neighborhood rates and gaps should be interpreted alongside "
        "their margins of error and reliability classifications."
    )


# ============================================================
# PAGE 3: EDUCATION
# ============================================================

elif page == "Education":

    section_heading(
        "03 / EDUCATION",
        "Educational access and outcomes",
        "Explore selected education indicators transcribed "
        "from the State of Black Chattanooga report summary."
    )

    education = pd.DataFrame([
        {
            "Indicator": "Preschool / nursery enrollment",
            "Black": 15,
            "White": 29,
            "Theme": "Early learning",
            "Year": "2024"
        },
        {
            "Indicator": "College / graduate enrollment",
            "Black": 40,
            "White": 41,
            "Theme": "Postsecondary",
            "Year": "2024"
        },
        {
            "Indicator": "Bachelor's degree attainment",
            "Black": 10,
            "White": 28,
            "Theme": "Postsecondary",
            "Year": "2026 report summary"
        },
        {
            "Indicator": "TNReady on-grade-level performance",
            "Black": 23,
            "White": 60,
            "Theme": "School outcomes",
            "Year": "2026 report summary"
        },
        {
            "Indicator": "Ready Graduate rate",
            "Black": 47,
            "White": 73,
            "Theme": "School outcomes",
            "Year": "2026 report summary"
        }
    ])

    education_trend = pd.DataFrame({
        "Report year": [2022, 2024, 2026],
        "Education Index": [60, 60, 55]
    })

    a, b = st.columns([1, 1.2])

    with a:

        fig = px.area(
            education_trend,
            x="Report year",
            y="Education Index",
            markers=True,
            title="Education Index Trend"
        )

        fig.update_traces(
            line_color=RED,
            fillcolor="rgba(225,43,50,0.18)"
        )

        fig.update_yaxes(
            range=[0, 100],
            ticksuffix="%"
        )

        st.plotly_chart(
            polish(fig, 350),
            use_container_width=True
        )

    with b:

        st.metric(
            "2026 Education Index",
            "55%",
            "−5 points compared with 2024"
        )

        st.markdown("""
        <div class="insight">
            <b>Education is more than one outcome.</b><br>
            Enrollment, attainment, achievement, and readiness
            measure different stages of educational opportunity.
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")

    themes = st.multiselect(
        "Filter education themes",
        education["Theme"].unique().tolist(),
        default=education["Theme"].unique().tolist()
    )

    filtered = education[
        education["Theme"].isin(themes)
    ].copy()

    if not filtered.empty:

        filtered["Gap"] = filtered["White"] - filtered["Black"]

        chart_style = st.radio(
            "Comparison style",
            ["Grouped bars", "Gap ranking"],
            horizontal=True
        )

        if chart_style == "Grouped bars":

            long = filtered.melt(
                id_vars=["Indicator", "Year", "Theme"],
                value_vars=["Black", "White"],
                var_name="Group",
                value_name="Share"
            )

            fig = px.bar(
                long,
                x="Share",
                y="Indicator",
                color="Group",
                barmode="group",
                orientation="h",
                color_discrete_map={
                    "Black": RED,
                    "White": "#BDBDBD"
                },
                title="Education Indicators by Group"
            )

            fig.update_xaxes(
                range=[0, 100],
                ticksuffix="%"
            )

        else:

            fig = px.bar(
                filtered.sort_values("Gap"),
                x="Gap",
                y="Indicator",
                orientation="h",
                text="Gap",
                color="Gap",
                color_continuous_scale=[
                    "#6B6B6B", RED
                ],
                title="Difference in Percentage Points"
            )

            fig.update_xaxes(
                title="White minus Black (percentage points)"
            )

        st.plotly_chart(
            polish(fig, 430),
            use_container_width=True
        )

        st.dataframe(
            filtered,
            hide_index=True,
            use_container_width=True
        )

        download_csv(
            filtered,
            "education_indicators.csv",
            "Download education data"
        )

    else:
        st.info("Select at least one education theme.")

    st.caption(
        "The underlying years vary by indicator. Verify original report "
        "chart notes before treating these figures as a common-year comparison."
    )


# ============================================================
# PAGE 4: NEIGHBORHOODS
# ============================================================

elif page == "Neighborhoods":

    require_data(six_neighborhoods, "six_neighborhood_comparison.csv")
    require_data(neighborhoods, "final_neighborhood_research_dataset_clean.csv")

    if tracts is None:
        st.error("The 2024 census tract GeoJSON file is missing.")
        st.stop()

    section_heading(
        "04 / EXPLORE THE COMMUNITY",
        "Neighborhoods and census tract geography",
        "Explore all 87 Hamilton County census tracts and "
        "compare six selected neighborhoods over time."
    )

    st.subheader("Interactive census tract map")

    map_col1, map_col2 = st.columns(2)

    with map_col1:
        indicator = st.selectbox(
            "Map indicator",
            [
                "Population",
                "Poverty Rate",
                "Homeownership Rate",
                "Renter Rate"
            ]
        )

    with map_col2:
        race = st.selectbox(
            "Population group",
            ["Black", "White"]
        )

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

    map_data = tracts.copy()

    map_data[selected_column] = pd.to_numeric(
        map_data[selected_column],
        errors="coerce"
    )

    map_data = map_data.dropna(subset=[selected_column])

    geojson = tracts.__geo_interface__

    fig = px.choropleth_map(
        map_data,
        geojson=geojson,
        locations="GEOID",
        featureidkey="properties.GEOID",
        color=selected_column,
        color_continuous_scale="Reds",
        map_style="carto-darkmatter",
        zoom=9,
        center={
            "lat": 35.0456,
            "lon": -85.3097
        },
        opacity=0.75,
        hover_name="NAME",
        hover_data={
            "GEOID": True,
            selected_column: ":.2f"
        },
        labels={
            selected_column: indicator
        }
    )

    fig.update_layout(
        title=f"{race} {indicator} by Census Tract",
        height=650,
        margin=dict(l=0, r=0, t=50, b=0),
        paper_bgcolor=BLACK,
        font_color=WHITE
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
        config={"displaylogo": False}
    )

    st.caption(
        "Source: 2024 ACS 5-year estimates. "
        "Map geography: 87 Hamilton County census tracts."
    )

    st.markdown("---")

    st.subheader("Compare selected neighborhoods")

    selected_neighborhood = st.selectbox(
        "Neighborhood",
        sorted(six_neighborhoods["Neighborhood"].unique()),
        key="map_neighborhood"
    )

    selected_data = six_neighborhoods[
        six_neighborhoods["Neighborhood"] == selected_neighborhood
    ].sort_values("ACS Period")

    left, right = st.columns(2)

    with left:

        fig = go.Figure()

        fig.add_trace(
            go.Scatter(
                x=selected_data["ACS Period"],
                y=selected_data["Black Poverty Rate (%)"],
                name="Black",
                mode="lines+markers",
                line=dict(color=RED, width=3)
            )
        )

        fig.add_trace(
            go.Scatter(
                x=selected_data["ACS Period"],
                y=selected_data["White Poverty Rate (%)"],
                name="White",
                mode="lines+markers",
                line=dict(color="#D9D9D9", width=3)
            )
        )

        fig.update_layout(
            title="Poverty Rate Trends",
            yaxis_title="Poverty rate (%)",
            xaxis_title="ACS period"
        )

        fig.update_yaxes(range=[0, 100])

        st.plotly_chart(
            polish(fig, 350),
            use_container_width=True
        )

    with right:

        fig = go.Figure()

        fig.add_trace(
            go.Scatter(
                x=selected_data["ACS Period"],
                y=selected_data["Black Homeownership Rate (%)"],
                name="Black",
                mode="lines+markers",
                line=dict(color=RED, width=3)
            )
        )

        fig.add_trace(
            go.Scatter(
                x=selected_data["ACS Period"],
                y=selected_data["White Homeownership Rate (%)"],
                name="White",
                mode="lines+markers",
                line=dict(color="#D9D9D9", width=3)
            )
        )

        fig.update_layout(
            title="Homeownership Rate Trends",
            yaxis_title="Homeownership rate (%)",
            xaxis_title="ACS period"
        )

        fig.update_yaxes(range=[0, 100])

        st.plotly_chart(
            polish(fig, 350),
            use_container_width=True
        )

    st.dataframe(
        selected_data,
        hide_index=True,
        use_container_width=True
    )

    download_csv(
        selected_data,
        "selected_neighborhood.csv",
        "Download neighborhood comparison"
    )


# ============================================================
# PAGE 5: RESEARCH FINDINGS
# ============================================================

elif page == "Research Findings":

    require_data(uncertainty, "acs_uncertainty_validation.csv")
    require_data(changes, "acs_changes_over_time.csv")
    require_data(neighborhoods, "final_neighborhood_research_dataset_clean.csv")

    section_heading(
        "05 / RESEARCH & ANALYSIS",
        "What does the longitudinal data reveal?",
        "Explore changes in poverty and homeownership "
        "across the 77 census tracts with consistent geography."
    )

    st.markdown("""
    <div class="insight">
        <b>Why compare consistent geography?</b><br>
        Census tract boundaries changed between reporting periods.
        This comparison uses 77 matching tract identifiers to
        reduce the risk of confusing geographic changes with
        socioeconomic changes.
    </div>
    """, unsafe_allow_html=True)

    selected_measure = st.selectbox(
        "Select a measure",
        [
            "Black Poverty Rate",
            "White Poverty Rate",
            "Black Homeownership Rate",
            "White Homeownership Rate",
            "Poverty Gap (pp)",
            "Homeownership Gap (pp)"
        ]
    )

    selected_geoid = st.selectbox(
        "Select a census tract",
        uncertainty["GEOID"].astype(str).tolist()
    )

    row = uncertainty[
        uncertainty["GEOID"].astype(str) == selected_geoid
    ].iloc[0]

    trend_data = pd.DataFrame({
        "ACS Period": [2010, 2019, 2024],
        "Value": [
            row[f"2010 {selected_measure}"],
            row[f"2019 {selected_measure}"],
            row[f"2024 {selected_measure}"]
        ]
    })

    fig = px.line(
        trend_data,
        x="ACS Period",
        y="Value",
        markers=True,
        title=f"{selected_measure} — Tract {selected_geoid}"
    )

    fig.update_traces(
        line_color=RED,
        line_width=4,
        marker_size=11
    )

    fig.update_layout(
        xaxis_title="ACS reporting period",
        yaxis_title=selected_measure
    )

    st.plotly_chart(
        polish(fig, 400),
        use_container_width=True
    )

    st.markdown("---")

    st.subheader("Uncertainty and reliability")

    selected_period = st.selectbox(
        "Assessment period",
        [2010, 2019, 2024],
        index=2,
        key="research_period"
    )

    st.write(
        "Approximate 90% interval assessments for the selected tract:"
    )

    assessment_cols = [
        f"{selected_period} Poverty Gap Assessment",
        f"{selected_period} Homeownership Gap Assessment",
        f"{selected_period} Poverty Parity Assessment",
        f"{selected_period} Homeownership Parity Assessment"
    ]

    assessment_data = pd.DataFrame({
        "Assessment": [
            "Poverty gap",
            "Homeownership gap",
            "Poverty parity",
            "Homeownership parity"
        ],
        "Result": [
            row[col] for col in assessment_cols
        ]
    })

    st.dataframe(
        assessment_data,
        hide_index=True,
        use_container_width=True
    )

    st.caption(
        "These are approximate screening intervals derived from ACS "
        "margins of error. They are not definitive statistical tests."
    )

    st.markdown("---")

    st.subheader("Changes over time")

    measure_options = changes["Measure"].dropna().unique().tolist()

    chosen_change_measure = st.selectbox(
        "Measure to investigate",
        measure_options
    )

    period_comparison = st.radio(
        "Comparison period",
        ["2010–2019", "2019–2024", "2010–2024"],
        horizontal=True
    )

    period_lookup = {
        "2010–2019": (2010, 2019),
        "2019–2024": (2019, 2024),
        "2010–2024": (2010, 2024)
    }

    earlier, later = period_lookup[period_comparison]

    change_subset = changes[
        (changes["Measure"] == chosen_change_measure)
        & (changes["Earlier Period"] == earlier)
        & (changes["Later Period"] == later)
    ].copy()

    if not change_subset.empty:

        change_subset = change_subset.sort_values("Change")

        fig = px.bar(
            change_subset,
            x="Change",
            y="GEOID",
            orientation="h",
            color="Change",
            color_continuous_scale=[
                "#6B6B6B", RED
            ],
            hover_data=[
                "Earlier Value",
                "Later Value",
                "Change Assessment"
            ],
            title=f"{chosen_change_measure}: {period_comparison}"
        )

        fig.update_layout(
            yaxis_title="Census tract",
            xaxis_title="Change"
        )

        st.plotly_chart(
            polish(fig, 650),
            use_container_width=True
        )

        download_csv(
            change_subset,
            "acs_changes_selected.csv",
            "Download displayed changes"
        )

    st.markdown("---")

    st.subheader("Neighborhood research classifications")

    priority_counts = (
        neighborhoods[
            ["Neighborhood", "Priority Category"]
        ]
        .drop_duplicates()
        ["Priority Category"]
        .value_counts()
        .reset_index()
    )

    priority_counts.columns = [
        "Priority Category",
        "Neighborhood-period records"
    ]

    fig = px.bar(
        priority_counts,
        x="Priority Category",
        y="Neighborhood-period records",
        color="Priority Category",
        color_discrete_sequence=[
            RED, "#F2B66D", "#BDBDBD", "#777777"
        ],
        title="Research Screening Categories"
    )

    st.plotly_chart(
        polish(fig, 350),
        use_container_width=True
    )

    st.caption(
        "Priority categories are exploratory screening classifications. "
        "They are not official neighborhood rankings."
    )


# ============================================================
# PAGE 6: PUBLICATIONS
# ============================================================

elif page == "Publications":

    section_heading(
        "06 / KNOWLEDGE & TRANSPARENCY",
        "Publications and research resources",
        "Explore the source reports, research methodology, "
        "data documentation, and downloadable datasets."
    )

    st.subheader("Original State of Black Chattanooga reports")

    st.write(
        "The original reports provide the broader context "
        "for the indicators summarized in this dashboard."
    )

    st.link_button(
        "Urban League of Greater Chattanooga Reports",
        "https://www.ulchatt.net/reports/",
        use_container_width=True
    )

    st.link_button(
        "State of Black Chattanooga 2024 Report",
        "https://www.ulchatt.net/s/state-of-black-chattanooga-2024-BOOK-FINAL-01.pdf",
        use_container_width=True
    )

    st.link_button(
        "State of Black Chattanooga 2022 Report",
        "https://www.ulchatt.net/s/UL-State-of-Black-Chattanooga-Booklet-20221.pdf",
        use_container_width=True
    )

    st.markdown("---")

    st.subheader("Research documentation")

    documentation = {
        "Research Methodology and Findings":
            "research_methodology_and_findings.md",
        "Data Source Audit":
            "data_source_audit.md",
        "Reproduction Guide":
            "reproduction_guide.md"
    }

    for title, filename in documentation.items():

        content = load_markdown(filename)

        with st.expander(title):

            if content is not None:
                st.markdown(content)

                st.download_button(
                    f"Download {title}",
                    content,
                    file_name=filename,
                    mime="text/markdown"
                )

            else:
                st.warning(
                    f"Documentation file not found: {filename}"
                )

    st.markdown("---")

    st.subheader("Download research datasets")

    downloadable_files = [
        "final_neighborhood_research_dataset_clean.csv",
        "six_neighborhood_comparison.csv",
        "acs_uncertainty_validation.csv",
        "acs_changes_over_time.csv",
        "evidence_based_tract_priority_report.csv",
        "six_neighborhood_reliability_report.csv",
        "six_neighborhood_housing_diagnostic.csv",
        "common_tract_geography_audit.csv"
    ]

    for filename in downloadable_files:

        path = DATA_DIR / filename

        if path.exists():

            data = pd.read_csv(path)

            st.download_button(
                label=f"Download {filename}",
                data=data.to_csv(index=False).encode("utf-8"),
                file_name=filename,
                mime="text/csv"
            )

    st.markdown("---")

    st.subheader("Data sources and limitations")

    st.markdown("""
    - U.S. Census Bureau American Community Survey 5-year estimates.
    - Historical comparison uses 77 common census tract identifiers.
    - Current 2024 map uses 87 Hamilton County census tracts.
    - ACS estimates contain sampling uncertainty.
    - Some neighborhood estimates require additional caution.
    - Priority categories are exploratory research tools.
    - The dashboard is descriptive and does not establish causation.
    """)


# ============================================================
# FOOTER
# ============================================================

st.divider()

st.caption(
    "STATE OF BLACK CHATTANOOGA | Community Data & Research | "
    "Hamilton County, Tennessee"
)

st.caption(
    "Data sources: U.S. Census Bureau and State of Black Chattanooga reports. "
    "Research findings should be interpreted alongside their documented "
    "methodological limitations."
)
