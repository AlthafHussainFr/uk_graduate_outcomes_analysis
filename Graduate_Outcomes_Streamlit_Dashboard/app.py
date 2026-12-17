from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# Page configuration

st.set_page_config(
    page_title="International Graduate Outcomes",
    layout="wide",
    initial_sidebar_state="expanded"
)

NAVY = "#24476B"
BLUE = "#345B78"
ORANGE = "#D18B47"
GREEN = "#299D78"
PURPLE = "#8064A2"
WHITE = "#FFFFFF"
TEXT = "#293B4D"
MUTED = "#718096"
BORDER = "#E3EAF1"

EARNINGS_COLOURS = {
    "Lower Quartile": BLUE,
    "Median Earnings": ORANGE,
    "Upper Quartile": GREEN
}

# Page design

st.markdown("""
<style>
:root { color-scheme: light; }
html, body, .stApp {
    background-color: #F7F9FC !important;
    color: #293B4D !important;
    font-family: Arial, sans-serif;
}
[data-testid="stAppViewContainer"], [data-testid="stMain"] {
    background-color: #F7F9FC !important;
}
.block-container {
    max-width: 1500px;
    padding: 1.5rem 2.5rem 2rem 2.5rem;
}
h1, h2, h3, h4, p, label {
    color: #293B4D;
    font-family: Arial, sans-serif;
}
[data-testid="stCaptionContainer"] { color: #718096 !important; }
[data-testid="stSidebar"] {
    background-color: #F0F4F8 !important;
    border-right: 1px solid #E0E7EF;
}
[data-testid="stSidebar"] * { color: #293B4D !important; }
[data-testid="stSidebar"] [data-testid="stWidgetLabel"] {
    color: #40566B !important;
}
[data-testid="stSidebar"] [data-baseweb="select"],
[data-testid="stSidebar"] [data-baseweb="select"] > div {
    background-color: #FFFFFF !important;
    color: #293B4D !important;
}
.dashboard-header {
    background: linear-gradient(110deg, #24476B, #356F99);
    padding: 28px 32px;
    border-radius: 12px;
    border-bottom: 4px solid #299D78;
    margin-bottom: 22px;
}
.dashboard-header h1 {
    color: #FFFFFF !important;
    font-size: 30px;
    font-weight: 700;
    margin: 0;
}
.dashboard-header p {
    color: #E1EAF2 !important;
    font-size: 14px;
    margin-top: 9px;
    margin-bottom: 0;
}
div[role="radiogroup"] { gap: 8px; }
div[role="radiogroup"] label {
    background-color: #FFFFFF;
    border: 1px solid #DCE5ED;
    border-radius: 7px;
    padding: 9px 14px;
}
div[role="radiogroup"] label:hover {
    border-color: #299D78;
    background-color: #EAF5F1;
}
div[role="radiogroup"] p {
    font-size: 13px;
    font-weight: 600;
}
.section-title {
    color: #24476B;
    font-size: 23px;
    font-weight: 700;
    margin: 12px 0 5px;
}
.section-note {
    color: #718096;
    font-size: 13px;
    margin-bottom: 20px;
}
.metric-card {
    background-color: #FFFFFF;
    border: 1px solid #E3EAF1;
    border-top: 3px solid #299D78;
    border-radius: 10px;
    padding: 18px;
    min-height: 118px;
}
.metric-label {
    color: #718096;
    font-size: 13px;
    font-weight: 600;
}
.metric-value {
    color: #24476B;
    font-size: 27px;
    font-weight: 700;
    margin-top: 12px;
}
.metric-note {
    color: #718096;
    font-size: 11px;
    margin-top: 5px;
}
div[data-testid="stPlotlyChart"] {
    background-color: #FFFFFF;
    border: 1px solid #E3EAF1;
    border-radius: 10px;
    padding: 8px;
}
[data-testid="stDataFrame"], [data-testid="stTable"] {
    background-color: #FFFFFF;
    border: 1px solid #E3EAF1;
    border-radius: 9px;
}
input, textarea {
    background-color: #FFFFFF !important;
    color: #293B4D !important;
    border-color: #CBD5E1 !important;
}
[data-testid="stMain"] [data-baseweb="select"],
[data-testid="stMain"] [data-baseweb="select"] > div {
    background-color: #FFFFFF !important;
    color: #293B4D !important;
}
[data-testid="stExpander"] {
    background-color: #FFFFFF;
    border: 1px solid #E3EAF1;
    border-radius: 9px;
}
.stButton > button {
    background-color: #24476B !important;
    color: #FFFFFF !important;
    border: none !important;
    border-radius: 7px;
    font-weight: 600;
}
.stDownloadButton > button {
    background-color: #E6F2ED !important;
    color: #176B50 !important;
    border: 1px solid #299D78 !important;
    border-radius: 8px;
    font-weight: 700 !important;
}
.footer {
    text-align: center;
    color: #718096;
    padding: 18px;
    font-size: 12px;
}
hr { border-color: #E3EAF1; }
</style>
""", unsafe_allow_html=True)


# Chart and display functions

def style_chart(fig, height=450):
    fig.update_layout(
        template="plotly_white",
        height=height,
        font=dict(family="Arial", color=TEXT, size=12),
        title=dict(font=dict(size=18, color=NAVY), x=0.03),
        paper_bgcolor=WHITE,
        plot_bgcolor=WHITE,
        margin=dict(l=65, r=45, t=75, b=65),
        hoverlabel=dict(
            bgcolor=WHITE,
            bordercolor=BORDER,
            font=dict(color=TEXT)
        ),
        legend=dict(
            font=dict(color=TEXT),
            title_font=dict(color=TEXT)
        )
    )
    fig.update_xaxes(
        showgrid=False,
        color=TEXT,
        linecolor=BORDER,
        showline=True,
        ticks="outside"
    )
    fig.update_yaxes(
        gridcolor="#E9EEF3",
        color=TEXT,
        linecolor=BORDER,
        showline=True,
        ticks="outside"
    )
    return fig


def show_chart(fig, height=450):
    st.plotly_chart(
        style_chart(fig, height),
        use_container_width=True,
        config={"displayModeBar": True}
    )


def heading(title, description=None):
    st.markdown(
        f'<div class="section-title">{title}</div>',
        unsafe_allow_html=True
    )
    if description:
        st.markdown(
            f'<div class="section-note">{description}</div>',
            unsafe_allow_html=True
        )


def metric(label, value, note=""):
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">{label}</div>
        <div class="metric-value">{value}</div>
        <div class="metric-note">{note}</div>
    </div>
    """, unsafe_allow_html=True)


def numeric(data, column):
    if column not in data.columns:
        return pd.Series(index=data.index, dtype="float64")
    return pd.to_numeric(data[column], errors="coerce")


def total_rows(data):
    if "sex" not in data.columns:
        return data.copy()

    result = data[
        data["sex"].astype(str).str.strip().str.lower() == "total"
    ].copy()

    return result


def male_female_rows(data):
    if "sex" not in data.columns:
        return data.iloc[0:0].copy()

    return data[
        data["sex"].astype(str).str.strip().str.lower().isin(
            ["male", "female"]
        )
    ].copy()


def group_sum(data, groups, value):
    temp = data.copy()
    temp[value] = numeric(temp, value)
    temp = temp.dropna(subset=groups + [value])

    return temp.groupby(
        groups, as_index=False, observed=True
    )[value].sum()


def group_mean(data, groups, value):
    temp = data.copy()
    temp[value] = numeric(temp, value)
    temp = temp.dropna(subset=groups + [value])

    return temp.groupby(
        groups, as_index=False, observed=True
    )[value].mean()


def group_median(data, groups, value):
    temp = data.copy()
    temp[value] = numeric(temp, value)
    temp = temp.dropna(subset=groups + [value])

    return temp.groupby(
        groups, as_index=False, observed=True
    )[value].median()


def apply_filters(data, filters):
    result = data.copy()

    for column, selected in filters.items():
        if selected:
            result = result[
                result[column].astype(str).isin(selected)
            ].copy()

    return result


# Load dataset

DATA_FILE = Path(__file__).parent / "cleaned_dataset.csv"


@st.cache_data
def load_data(file_path):
    data = pd.read_csv(file_path)
    data.columns = data.columns.str.strip()

    numeric_columns = [
        "grads", "grads_uk", "unmatched_percent", "overseas_percent",
        "matched", "activity_not_captured", "no_sust_dest",
        "sust_emp_only", "sust_emp_with_or_without_fs",
        "sust_emp_fs_or_both", "fs_with_or_without_sust_emp",
        "earnings_LQ", "earnings_median", "earnings_UQ"
    ]

    for column in numeric_columns:
        if column in data.columns:
            data[column] = pd.to_numeric(
                data[column], errors="coerce"
            )

    for column in data.select_dtypes(
        include=["object", "string"]
    ).columns:
        data[column] = data[column].astype("string").str.strip()

    return data


if not DATA_FILE.exists():
    st.error(
        "Dataset not found. Place cleaned_dataset.csv in the same folder "
        "as app.py."
    )
    st.stop()

try:
    df = load_data(str(DATA_FILE))
except Exception as error:
    st.error(f"Unable to load the dataset: {error}")
    st.stop()

required_columns = [
    "academic_year", "country_of_domicile", "qualification_level",
    "sex", "grads", "earnings_median", "sust_emp_only"
]

missing = [
    column for column in required_columns
    if column not in df.columns
]

if missing:
    st.error(f"The dataset is missing required columns: {missing}")
    st.stop()


# Navigation and filters

st.markdown("""
<div class="dashboard-header">
    <h1>International Graduate Outcomes</h1>
    <p>Graduate Labour Market Analysis | Employment, Earnings and Further Study</p>
</div>
""", unsafe_allow_html=True)

pages = [
    "Overview",
    "Country Analysis",
    "Qualification Analysis",
    "Employment Analysis",
    "Earnings Analysis",
    "Gender Analysis",
    "Data Explorer"
]

page = st.radio(
    "Dashboard Navigation",
    pages,
    horizontal=True,
    label_visibility="collapsed"
)

st.divider()

with st.sidebar:
    st.markdown("## Dashboard Filters")
    st.caption("Choose the data you want to explore.")
    st.divider()

    filter_columns = [
        ("academic_year", "Academic Year"),
        ("country_of_domicile", "Country of Domicile"),
        ("qualification_level", "Qualification Level"),
        ("sex", "Gender"),
        ("country_of_domicile_grouped", "Country Group")
    ]

    selected_filters = {}

    for column, label in filter_columns:
        if column in df.columns:
            options = sorted(
                df[column].dropna().astype(str).unique().tolist()
            )

            selected_filters[column] = st.multiselect(
                label,
                options,
                placeholder=f"All {label.lower()}",
                key=f"filter_{column}"
            )

    st.divider()
    st.caption(f"Total cleaned records: {len(df):,}")

filtered_df = apply_filters(df, selected_filters)

if filtered_df.empty:
    st.warning(
        "No records match the selected filters. Please change the filters."
    )
    st.stop()

overall = total_rows(filtered_df)
gender_data = male_female_rows(filtered_df)

st.caption(
    f"Showing {len(filtered_df):,} of {len(df):,} cleaned records"
)


# Overview

if page == "Overview":
    heading(
        "Dashboard Overview",
        "Overall graduate figures use Total gender records. "
        "Country and gender totals use Male and Female records where specified."
    )

    total = total_rows(filtered_df)

    graduates = numeric(total, "grads").sum()
    matched = numeric(total, "matched").sum()
    median_earnings = numeric(total, "earnings_median").median()
    country_count = total["country_of_domicile"].nunique()

    cols = st.columns(4)

    with cols[0]:
        metric(
            "Graduate Numbers",
            f"{graduates:,.0f}",
            "Sum of Total gender records"
        )

    with cols[1]:
        metric(
            "Matched Records",
            f"{matched:,.0f}",
            "Sum of matched records"
        )

    with cols[2]:
        metric(
            "Median Earnings",
            (
                f"£{median_earnings:,.0f}"
                if pd.notna(median_earnings) else "N/A"
            ),
            "Median of cleaned earnings_median values"
        )

    with cols[3]:
        metric(
            "Countries",
            f"{country_count:,}",
            "Countries in selected Total records"
        )

    st.divider()

    heading("Graduate Numbers Over Academic Years")

    year_data = group_sum(
        total, ["academic_year"], "grads"
    ).sort_values("academic_year")

    if not year_data.empty:
        fig = px.line(
            year_data,
            x="academic_year",
            y="grads",
            markers=True,
            title="Graduate Numbers Over Academic Years",
            labels={
                "academic_year": "Academic Year",
                "grads": "Number of Graduates"
            },
            color_discrete_sequence=[BLUE]
        )

        fig.update_traces(
            line=dict(width=3),
            marker=dict(size=8)
        )

        show_chart(fig, 450)

    heading("Graduate Numbers by Qualification")

    qualification_data = group_sum(
        total, ["qualification_level"], "grads"
    ).sort_values("grads", ascending=False)

    if not qualification_data.empty:
        fig = px.bar(
            qualification_data,
            x="qualification_level",
            y="grads",
            title="Number of Graduates by Qualification Level",
            labels={
                "qualification_level": "Qualification Level",
                "grads": "Number of Graduates"
            },
            text="grads",
            color_discrete_sequence=[BLUE]
        )

        fig.update_traces(
            texttemplate="%{y:,.0f}",
            textposition="outside"
        )

        show_chart(fig, 430)

    heading("Graduate Numbers by Country")

    country_data = group_sum(
        male_female_rows(filtered_df),
        ["country_of_domicile"],
        "grads"
    ).sort_values("grads", ascending=False)

    if not country_data.empty:
        fig = px.bar(
            country_data.sort_values("grads"),
            x="grads",
            y="country_of_domicile",
            orientation="h",
            title="Graduate Numbers by Country",
            labels={
                "grads": "Number of Graduates",
                "country_of_domicile": "Country"
            },
            color_discrete_sequence=[BLUE]
        )

        show_chart(fig, 650)

    heading("Distribution of Median Graduate Earnings")

    values = numeric(
        filtered_df, "earnings_median"
    ).dropna()

    values = values[values > 0]

    if not values.empty:
        ranges = pd.cut(
            values,
            bins=[
                0, 15000, 20000, 25000, 30000,
                35000, 40000, 50000, float("inf")
            ],
            labels=[
                "Below £15k", "£15k–£20k", "£20k–£25k",
                "£25k–£30k", "£30k–£35k", "£35k–£40k",
                "£40k–£50k", "Above £50k"
            ],
            ordered=True
        )

        counts = ranges.value_counts(
            sort=False
        ).rename_axis(
            "Earnings Range"
        ).reset_index(
            name="Number of Records"
        )

        fig = px.bar(
            counts,
            x="Earnings Range",
            y="Number of Records",
            title="Distribution of Median Graduate Earnings",
            text="Number of Records",
            color_discrete_sequence=[BLUE]
        )

        fig.update_traces(
            texttemplate="%{y:,.0f}",
            textposition="outside"
        )

        show_chart(fig, 480)


# Country Analysis

elif page == "Country Analysis":
    heading(
        "Country Analysis",
        "Graduate totals use Male and Female records. "
        "Earnings use the mean of Total records."
    )

    country_grads = group_sum(
        male_female_rows(filtered_df),
        ["country_of_domicile"],
        "grads"
    ).sort_values("grads", ascending=False)

    if not country_grads.empty:
        col1, col2 = st.columns(2)

        with col1:
            heading("Graduate Numbers by Country")

            fig = px.bar(
                country_grads.sort_values("grads").tail(15),
                x="grads",
                y="country_of_domicile",
                orientation="h",
                title="Top 15 Countries by Graduate Numbers",
                labels={
                    "grads": "Number of Graduates",
                    "country_of_domicile": "Country"
                },
                color_discrete_sequence=[BLUE]
            )

            show_chart(fig, 600)

        with col2:
            heading("Graduate Distribution")

            fig = px.pie(
                country_grads,
                names="country_of_domicile",
                values="grads",
                hole=0.5,
                title="Graduate Distribution by Country"
            )

            fig.update_traces(
                textposition="inside",
                texttemplate="%{percent:.1%}"
            )

            show_chart(fig, 600)

    if "country_of_domicile_grouped" in filtered_df.columns:
        heading("Country Group Comparison")

        group_data = group_sum(
            total_rows(filtered_df),
            ["country_of_domicile_grouped"],
            "grads"
        ).sort_values("grads", ascending=False)

        if not group_data.empty:
            fig = px.bar(
                group_data,
                x="country_of_domicile_grouped",
                y="grads",
                title="Graduate Numbers by Country Group",
                labels={
                    "country_of_domicile_grouped": "Country Group",
                    "grads": "Number of Graduates"
                },
                color_discrete_sequence=[BLUE]
            )

            show_chart(fig, 450)

    heading("Average Median Graduate Earnings by Country")

    country_earnings = group_mean(
        total_rows(filtered_df),
        ["country_of_domicile"],
        "earnings_median"
    ).sort_values("earnings_median", ascending=False)

    if not country_earnings.empty:
        fig = px.bar(
            country_earnings.sort_values(
                "earnings_median"
            ).tail(15),
            x="earnings_median",
            y="country_of_domicile",
            orientation="h",
            title="Average Median Graduate Earnings by Country",
            labels={
                "earnings_median": "Average Median Earnings (£)",
                "country_of_domicile": "Country"
            },
            color_discrete_sequence=[GREEN]
        )

        fig.update_traces(
            texttemplate="£%{x:,.0f}",
            textposition="outside",
            cliponaxis=False
        )

        show_chart(fig, 600)


# Qualification Analysis

elif page == "Qualification Analysis":
    heading(
        "Qualification Analysis",
        "Overall qualification totals use Total records. "
        "Gender comparisons use Male and Female records."
    )

    total = total_rows(filtered_df)

    q_counts = group_sum(
        total, ["qualification_level"], "grads"
    ).sort_values("grads", ascending=False)

    q_gender = group_sum(
        male_female_rows(filtered_df),
        ["qualification_level", "sex"],
        "grads"
    )

    q_earnings = group_mean(
        total, ["qualification_level"], "earnings_median"
    ).sort_values("earnings_median", ascending=False)

    col1, col2 = st.columns(2)

    with col1:
        heading("Graduate Numbers by Qualification")

        if not q_counts.empty:
            fig = px.bar(
                q_counts,
                x="qualification_level",
                y="grads",
                title="Number of Graduates by Qualification Level",
                labels={
                    "qualification_level": "Qualification Level",
                    "grads": "Number of Graduates"
                },
                color_discrete_sequence=[BLUE]
            )

            fig.update_traces(
                texttemplate="%{y:,.0f}",
                textposition="outside"
            )

            show_chart(fig, 480)

    with col2:
        heading("Average Median Earnings by Qualification")

        if not q_earnings.empty:
            fig = px.bar(
                q_earnings,
                x="qualification_level",
                y="earnings_median",
                title="Graduate Earnings by Qualification Level",
                labels={
                    "qualification_level": "Qualification Level",
                    "earnings_median": "Average Median Earnings (£)"
                },
                color_discrete_sequence=[GREEN]
            )

            fig.update_traces(
                texttemplate="£%{y:,.0f}",
                textposition="outside"
            )

            show_chart(fig, 480)

    heading("Graduate Numbers by Qualification and Gender")

    if not q_gender.empty:
        fig = px.bar(
            q_gender,
            x="qualification_level",
            y="grads",
            color="sex",
            barmode="group",
            title="Graduate Numbers by Qualification Level and Gender",
            labels={
                "qualification_level": "Qualification Level",
                "grads": "Number of Graduates",
                "sex": "Gender"
            },
            color_discrete_map={
                "Male": BLUE,
                "Female": ORANGE
            }
        )

        fig.update_traces(
            texttemplate="%{y:,.0f}",
            textposition="outside"
        )

        show_chart(fig, 500)

    quartile_cols = [
        c for c in [
            "earnings_LQ",
            "earnings_median",
            "earnings_UQ"
        ]
        if c in total.columns
    ]

    if quartile_cols:
        heading("Lower Quartile, Median and Upper Quartile Earnings")

        quartiles = (
            total.groupby(
                "qualification_level",
                observed=True
            )[quartile_cols]
            .median()
            .reset_index()
        )

        quartiles = quartiles.melt(
            id_vars="qualification_level",
            var_name="Earnings Measure",
            value_name="Earnings (£)"
        )

        quartiles["Earnings Measure"] = quartiles[
            "Earnings Measure"
        ].map({
            "earnings_LQ": "Lower Quartile",
            "earnings_median": "Median Earnings",
            "earnings_UQ": "Upper Quartile"
        })

        fig = px.bar(
            quartiles,
            x="qualification_level",
            y="Earnings (£)",
            color="Earnings Measure",
            barmode="group",
            title="Earnings Distribution by Qualification",
            color_discrete_map=EARNINGS_COLOURS
        )

        show_chart(fig, 520)


# Employment Analysis

elif page == "Employment Analysis":
    heading(
        "Employment Analysis",
        "Explore sustained employment across countries, qualifications "
        "and academic years."
    )

    total = total_rows(filtered_df)

    heading("Sustained Employment Values by Country")

    employment_sum = group_sum(
        total,
        ["country_of_domicile"],
        "sust_emp_only"
    ).sort_values("sust_emp_only", ascending=True)

    if not employment_sum.empty:
        st.info(
            "This chart shows the sum of sustained-employment percentage "
            "values by country. The sum should not be interpreted as a "
            "number of employed graduates or as a country employment rate."
        )

        fig = px.bar(
            employment_sum,
            x="sust_emp_only",
            y="country_of_domicile",
            orientation="h",
            title="Graduate Employment by Country",
            labels={
                "sust_emp_only": "Sum of Sustained Employment Values",
                "country_of_domicile": "Country"
            },
            color_discrete_sequence=[BLUE]
        )

        fig.update_traces(
            texttemplate="%{x:,.1f}",
            textposition="outside"
        )

        show_chart(fig, 650)

    heading("Average Sustained Employment by Country and Qualification")

    employment_summary = group_mean(
        total,
        ["country_of_domicile", "qualification_level"],
        "sust_emp_only"
    )

    if not employment_summary.empty:
        fig = px.bar(
            employment_summary,
            x="country_of_domicile",
            y="sust_emp_only",
            color="qualification_level",
            barmode="group",
            title="Average Graduate Employment by Country and Qualification",
            labels={
                "country_of_domicile": "Country",
                "sust_emp_only": "Average Sustained Employment (%)",
                "qualification_level": "Qualification Level"
            },
            color_discrete_map={
                "First-degree": BLUE,
                "Level 7": ORANGE
            }
        )

        fig.update_layout(xaxis_tickangle=-45)
        show_chart(fig, 620)

    heading("Graduate Employment by Academic Year and Qualification")

    heat_data = total.copy()
    heat_data["sust_emp_only"] = numeric(
        heat_data, "sust_emp_only"
    )

    heat_data = heat_data.dropna(
        subset=[
            "academic_year",
            "qualification_level",
            "sust_emp_only"
        ]
    )

    if not heat_data.empty:
        pivot = heat_data.groupby(
            ["academic_year", "qualification_level"]
        )["sust_emp_only"].mean().unstack()

        fig = px.imshow(
            pivot,
            text_auto=",.2f",
            color_continuous_scale="Blues",
            aspect="auto",
            labels={
                "x": "Qualification Level",
                "y": "Academic Year",
                "color": "Average Employment (%)"
            },
            title="Graduate Employment by Academic Year and Qualification"
        )

        fig.update_yaxes(autorange="reversed")
        show_chart(fig, 540)

    heading("Graduate Numbers vs Sustained Employment")

    scatter = total.copy()
    scatter["grads"] = numeric(scatter, "grads")
    scatter["sust_emp_only"] = numeric(
        scatter, "sust_emp_only"
    )

    scatter = scatter.dropna(
        subset=["grads", "sust_emp_only"]
    )

    if not scatter.empty:
        fig = px.scatter(
            scatter,
            x="grads",
            y="sust_emp_only",
            hover_data=[
                "country_of_domicile",
                "academic_year"
            ],
            title="Graduate Numbers vs Sustained Employment",
            labels={
                "grads": "Number of Graduates",
                "sust_emp_only": "Sustained Employment (%)"
            },
            color_discrete_sequence=[BLUE]
        )

        fig.update_traces(
            marker=dict(size=8, opacity=0.65)
        )

        show_chart(fig, 500)


# Earnings Analysis

elif page == "Earnings Analysis":
    heading(
        "Earnings Analysis",
        "Explore graduate earnings across academic years, "
        "qualifications and countries."
    )

    total = total_rows(filtered_df)

    earnings_cols = [
        c for c in [
            "earnings_LQ",
            "earnings_median",
            "earnings_UQ"
        ]
        if c in total.columns
    ]

    if earnings_cols:
        heading("Average Median Graduate Earnings Over Academic Years")

        year_earnings = group_mean(
            total,
            ["academic_year"],
            "earnings_median"
        ).sort_values("academic_year")

        if not year_earnings.empty:
            fig = px.line(
                year_earnings,
                x="academic_year",
                y="earnings_median",
                markers=True,
                title="Average Median Graduate Earnings Over Academic Years",
                labels={
                    "academic_year": "Academic Year",
                    "earnings_median": "Average Median Graduate Earnings (£)"
                },
                color_discrete_sequence=[BLUE]
            )

            fig.update_traces(
                line=dict(width=3),
                marker=dict(size=8)
            )

            show_chart(fig, 500)

        heading("Average Median Graduate Earnings by Qualification")

        qualification_earnings = group_mean(
            total,
            ["qualification_level"],
            "earnings_median"
        ).sort_values("earnings_median", ascending=False)

        if not qualification_earnings.empty:
            fig = px.bar(
                qualification_earnings,
                x="qualification_level",
                y="earnings_median",
                title="Graduate Earnings by Qualification Level",
                labels={
                    "qualification_level": "Qualification Level",
                    "earnings_median": "Average Median Earnings (£)"
                },
                color_discrete_sequence=[BLUE]
            )

            fig.update_traces(
                texttemplate="£%{y:,.0f}",
                textposition="outside"
            )

            show_chart(fig, 470)

        heading("Earnings Distribution by Country")

        country_earnings = group_mean(
            total,
            ["country_of_domicile"],
            "earnings_median"
        ).sort_values("earnings_median", ascending=True)

        if not country_earnings.empty:
            fig = px.bar(
                country_earnings,
                x="earnings_median",
                y="country_of_domicile",
                orientation="h",
                title="Average Median Graduate Earnings by Country",
                labels={
                    "earnings_median": "Average Median Earnings (£)",
                    "country_of_domicile": "Country"
                },
                color_discrete_sequence=[BLUE]
            )

            fig.update_traces(
                texttemplate="£%{x:,.0f}",
                textposition="outside"
            )

            show_chart(fig, 650)

        heading("Earnings Quartiles by Qualification")

        quartile_data = (
            total.groupby(
                "qualification_level",
                observed=True
            )[earnings_cols]
            .median()
            .reset_index()
        )

        quartile_data = quartile_data.melt(
            id_vars="qualification_level",
            var_name="Earnings Measure",
            value_name="Earnings (£)"
        )

        quartile_data["Earnings Measure"] = quartile_data[
            "Earnings Measure"
        ].map({
            "earnings_LQ": "Lower Quartile",
            "earnings_median": "Median Earnings",
            "earnings_UQ": "Upper Quartile"
        })

        fig = px.bar(
            quartile_data,
            x="qualification_level",
            y="Earnings (£)",
            color="Earnings Measure",
            barmode="group",
            title="Lower Quartile, Median and Upper Quartile Earnings",
            color_discrete_map=EARNINGS_COLOURS
        )

        show_chart(fig, 520)

    else:
        st.info(
            "No earnings columns are available in the cleaned dataset."
        )


# Gender Analysis

elif page == "Gender Analysis":
    heading(
        "Gender Analysis",
        "Male and Female records are used. Total records are excluded "
        "to prevent double-counting."
    )

    gender = male_female_rows(filtered_df).copy()

    if gender.empty:
        st.warning(
            "No Male or Female records are available for the selected filters."
        )

    else:
        gender["sex"] = (
            gender["sex"].astype(str).str.strip().str.title()
        )

        heading("Graduate Numbers by Gender")

        gender_counts = group_sum(
            gender, ["sex"], "grads"
        ).sort_values("grads", ascending=False)

        if not gender_counts.empty:
            fig = px.bar(
                gender_counts,
                x="sex",
                y="grads",
                title="Graduate Numbers by Gender",
                labels={
                    "sex": "Gender",
                    "grads": "Number of Graduates"
                },
                color="sex",
                color_discrete_map={
                    "Male": BLUE,
                    "Female": ORANGE
                }
            )

            fig.update_traces(
                texttemplate="%{y:,.0f}",
                textposition="outside"
            )

            show_chart(fig, 430)

        heading("Graduate Numbers by Qualification Level and Gender")

        q_gender = group_sum(
            gender,
            ["qualification_level", "sex"],
            "grads"
        )

        if not q_gender.empty:
            fig = px.bar(
                q_gender,
                x="qualification_level",
                y="grads",
                color="sex",
                barmode="group",
                title="Graduate Numbers by Qualification Level and Gender",
                labels={
                    "qualification_level": "Qualification Level",
                    "grads": "Number of Graduates",
                    "sex": "Gender"
                },
                color_discrete_map={
                    "Male": BLUE,
                    "Female": ORANGE
                }
            )

            fig.update_traces(
                texttemplate="%{y:,.0f}",
                textposition="outside"
            )

            show_chart(fig, 500)

        heading("Average Median Earnings by Country and Gender")

        country_gender_earnings = group_mean(
            gender,
            ["country_of_domicile", "sex"],
            "earnings_median"
        )

        if not country_gender_earnings.empty:
            fig = px.bar(
                country_gender_earnings,
                x="country_of_domicile",
                y="earnings_median",
                color="sex",
                barmode="group",
                title="Average Graduate Earnings by Country and Gender",
                labels={
                    "country_of_domicile": "Country",
                    "earnings_median": "Average Median Graduate Earnings (£)",
                    "sex": "Gender"
                },
                color_discrete_map={
                    "Male": BLUE,
                    "Female": ORANGE
                }
            )

            fig.update_layout(xaxis_tickangle=-45)

            fig.update_traces(
                texttemplate="£%{y:,.0f}",
                textposition="outside",
                cliponaxis=False
            )

            show_chart(fig, 650)

        heading("Graduate Numbers, Earnings and Gender")

        bubble = gender.copy()
        bubble["grads"] = numeric(bubble, "grads")
        bubble["earnings_median"] = numeric(
            bubble, "earnings_median"
        )

        bubble = bubble.dropna(
            subset=["grads", "earnings_median"]
        )

        bubble = bubble[
            (bubble["grads"] > 0)
            & (bubble["earnings_median"] > 0)
        ]

        if not bubble.empty:
            fig = px.scatter(
                bubble,
                x="grads",
                y="earnings_median",
                size="grads",
                color="sex",
                size_max=35,
                opacity=0.65,
                hover_data=[
                    "country_of_domicile",
                    "academic_year"
                ],
                title="Graduate Numbers, Earnings and Gender",
                labels={
                    "grads": "Number of Graduates",
                    "earnings_median": "Median Graduate Earnings (£)",
                    "sex": "Gender"
                },
                color_discrete_map={
                    "Male": BLUE,
                    "Female": ORANGE
                }
            )

            show_chart(fig, 550)

        heading("Relationship Between Graduate Numbers and Earnings")

        scatter = gender.copy()
        scatter["grads"] = numeric(scatter, "grads")
        scatter["earnings_median"] = numeric(
            scatter, "earnings_median"
        )

        scatter = scatter.dropna(
            subset=["grads", "earnings_median"]
        )

        if not scatter.empty:
            fig = px.scatter(
                scatter,
                x="grads",
                y="earnings_median",
                color="sex",
                opacity=0.65,
                hover_data=[
                    "country_of_domicile",
                    "academic_year"
                ],
                title="Relationship Between Graduate Numbers and Earnings",
                labels={
                    "grads": "Number of Graduates",
                    "earnings_median": "Median Graduate Earnings (£)",
                    "sex": "Gender"
                },
                color_discrete_map={
                    "Male": BLUE,
                    "Female": ORANGE
                }
            )

            show_chart(fig, 500)


# Data Explorer

elif page == "Data Explorer":
    heading(
        "Data Explorer",
        "Search, filter, view and download the selected records."
    )

    data = filtered_df.copy()

    search = st.text_input(
        "Search across all columns",
        placeholder="Enter a country, qualification or value..."
    )

    if search:
        mask = data.astype(str).apply(
            lambda col: col.str.contains(
                search,
                case=False,
                na=False,
                regex=False
            )
        ).any(axis=1)

        data = data[mask]

    with st.expander("Numeric Filters"):
        numeric_columns = data.select_dtypes(
            include=np.number
        ).columns.tolist()

        if numeric_columns and not data.empty:
            chosen = st.selectbox(
                "Choose numerical column",
                numeric_columns
            )

            vals = data[chosen].dropna()

            if not vals.empty:
                low_min = float(vals.min())
                high_max = float(vals.max())

                if low_min < high_max:
                    low, high = st.slider(
                        f"Select {chosen} range",
                        min_value=low_min,
                        max_value=high_max,
                        value=(low_min, high_max)
                    )

                    data = data[
                        data[chosen].between(low, high)
                    ]

    with st.expander("Category Filters"):
        category_columns = data.select_dtypes(
            include=["object", "category", "string"]
        ).columns.tolist()

        if category_columns and not data.empty:
            category = st.selectbox(
                "Choose category column",
                category_columns
            )

            options = sorted(
                data[category].dropna().astype(str).unique().tolist()
            )

            selected = st.multiselect(
                f"Select {category}",
                options,
                placeholder="All categories"
            )

            if selected:
                data = data[
                    data[category].astype(str).isin(selected)
                ]

    st.divider()

    heading("Filtered Records")
    st.caption(f"{len(data):,} records displayed")

    if not data.empty:
        col1, col2 = st.columns(2)

        with col1:
            sort_column = st.selectbox(
                "Sort by",
                data.columns.tolist()
            )

        with col2:
            sort_order = st.selectbox(
                "Sort order",
                ["Ascending", "Descending"]
            )

        data = data.sort_values(
            sort_column,
            ascending=(sort_order == "Ascending"),
            na_position="last"
        )

        st.dataframe(
            data,
            use_container_width=True,
            hide_index=True,
            height=470
        )

    else:
        st.info("No records match your search and filters.")

    csv_data = data.to_csv(
        index=False
    ).encode("utf-8-sig")

    st.download_button(
        label="Download Filtered Dataset (CSV)",
        data=csv_data,
        file_name="filtered_international_graduate_data.csv",
        mime="text/csv",
        use_container_width=True
    )


# Footer

st.divider()

st.markdown("""
<div class="footer">
    International Graduate Outcomes Dashboard<br>
    Data Analysis and Visualisation Project<br>
    © 2026 Althaf Hussain. All rights reserved.
</div>
""", unsafe_allow_html=True)
