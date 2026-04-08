"""
Layer 4: Location Layer — Geographic Analysis
Seven Layer Social Media Analytics Framework
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import sys, os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from utils.data_loader import load_data

st.set_page_config(page_title="Layer 4: Location", page_icon="🌍", layout="wide")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');
html,body,[class*="css"]{font-family:'Inter',sans-serif;}
.stApp{background:#0a0a0a;color:#ffffff;}
[data-testid="stSidebar"]{background:#1a1a1a;border-right:1px solid #333333;}
[data-testid="metric-container"]{background:#1a1a1a;border:1px solid #333333;border-radius:12px;padding:16px;}
[data-testid="stMetricLabel"]{color:#888888 !important;}
[data-testid="stMetricValue"]{color:#ffffff !important;}
h1,h2,h3{color:#ffffff !important;}
.stTabs [data-baseweb="tab-list"]{gap:8px;background:#1a1a1a;border-radius:10px;padding:4px;}
.stTabs [data-baseweb="tab"]{border-radius:8px;color:#888888;font-weight:500;}
.stTabs [aria-selected="true"]{background:linear-gradient(135deg,#10b981,#059669) !important;color:white !important;}
p, span, div, li, td, th, label { color: #ffffff !important; }
</style>
""", unsafe_allow_html=True)

df = load_data()

st.markdown("""
<div style='background:#1a1a1a;border:2px solid #333333;border-radius:16px;padding:28px 36px;margin-bottom:24px;'>
    <div style='font-size:0.75rem;color:#888888;font-weight:700;letter-spacing:3px;text-transform:uppercase;'>Layer 4 · Seven Layer Framework</div>
    <h1 style='font-size:1.9rem;font-weight:800;margin:8px 0 6px;'>🌍 Location Layer — Geographic Analysis</h1>
    <p style='color:#aaaaaa;font-size:0.9rem;margin:0;'>
        Mapping the global conversation around the iPhone 15 launch to understand geographic reach,
        regional sentiment differences, and market interest by country.
    </p>
</div>
""", unsafe_allow_html=True)

COUNTRY_COORDS = {
    "United States":  (37.09, -95.71),
    "India":          (20.59, 78.96),
    "United Kingdom": (55.37, -3.44),
    "Germany":        (51.16, 10.45),
    "Australia":      (-25.27, 133.77),
    "Canada":         (56.13, -106.35),
    "France":         (46.22, 2.21),
    "Japan":          (36.20, 138.25),
    "UAE":            (23.42, 53.84),
    "Brazil":         (-14.23, -51.92),
    "South Korea":    (35.90, 127.76),
    "Mexico":         (23.63, -102.55),
    "Singapore":      (1.35, 103.82),
    "South Africa":   (-30.56, 22.94),
    "Pakistan":       (30.37, 69.34),
    "Other":          (20.00, 0.00),
}

geo = df["location"].value_counts().reset_index()
geo.columns = ["Country", "Tweet Count"]
geo["lat"] = geo["Country"].map(lambda c: COUNTRY_COORDS.get(c, (0, 0))[0])
geo["lon"] = geo["Country"].map(lambda c: COUNTRY_COORDS.get(c, (0, 0))[1])
geo["Percentage"] = (geo["Tweet Count"] / len(df) * 100).round(1)

sent_by_country = df.groupby(["location", "sentiment"]).size().reset_index(name="count")
sent_piv = sent_by_country.pivot(index="location", columns="sentiment", values="count").fillna(0)
if "Positive" not in sent_piv.columns: sent_piv["Positive"] = 0
if "Negative" not in sent_piv.columns: sent_piv["Negative"] = 0
sent_piv["total"] = sent_piv.sum(axis=1)
sent_piv["pos_pct"] = (sent_piv["Positive"] / sent_piv["total"] * 100).round(1)
sent_piv = sent_piv.reset_index().rename(columns={"location": "Country"})

c1, c2, c3, c4 = st.columns(4)
with c1:
    st.metric("🌍 Countries Covered", len(geo[geo["Country"] != "Other"]))
with c2:
    top_country = geo.iloc[0]["Country"]
    st.metric("🏆 Top Country", top_country)
with c3:
    top_pct = geo.iloc[0]["Percentage"]
    st.metric("📊 Top Country Share", f"{top_pct}%")
with c4:
    intl = geo[geo["Country"] != "United States"]["Tweet Count"].sum()
    st.metric("🌐 International Tweets", f"{intl:,}")

st.markdown("---")

tab1, tab2, tab3 = st.tabs(["🗺️ Interactive Map", "📊 Country Rankings", "😊 Sentiment by Region"])

COLORS = {"Positive": "#10b981", "Negative": "#ef4444", "Neutral": "#6b7280"}

with tab1:
    st.markdown("#### Bubble Map — iPhone 15 Tweet Origins")

    geo_plot = geo[geo["Country"] != "Other"].copy()
    fig_map = px.scatter_geo(
        geo_plot,
        lat="lat",
        lon="lon",
        size="Tweet Count",
        color="Tweet Count",
        hover_name="Country",
        hover_data={"Tweet Count": True, "Percentage": True, "lat": False, "lon": False},
        color_continuous_scale=["#064e3b", "#10b981", "#6ee7b7"],
        size_max=50,
        projection="natural earth",
    )
    fig_map.update_layout(
        paper_bgcolor="#0a0a0a",
        plot_bgcolor="#0a0a0a",
        font_color="#ffffff",
        geo=dict(
            bgcolor="#0a0a0a",
            landcolor="#1a1a1a",
            oceancolor="#0a0a0a",
            showocean=True,
            showland=True,
            lakecolor="#0a0a0a",
            showlakes=True,
            countrycolor="#333333",
            showcountries=True,
            coastlinecolor="#333333",
            showcoastlines=True,
            framecolor="#333333",
        ),
        coloraxis_colorbar=dict(
            title="Tweets",
            tickfont=dict(color="#ffffff"),
            titlefont=dict(color="#ffffff"),
        ),
        margin=dict(t=10, b=10, l=0, r=0),
        height=500,
    )
    st.plotly_chart(fig_map, use_container_width=True)

    st.markdown("""
    <div style='background:#1a1a1a;border-left:4px solid #10b981;
        border-radius:0 8px 8px 0;padding:12px 16px;margin-top:12px;'>
        <b style='color:#10b981;'>Interpretation:</b>
        <span style='color:#aaaaaa;font-size:0.85rem;'>
        The iPhone 15 launch generated the highest social media activity in <b style='color:#ffffff;'>the United States and India</b>.
        This aligns with Apple's two largest iPhone markets globally. The strong presence from emerging markets (India, Pakistan, UAE)
        highlights Apple's growing influence outside traditional Western markets.
        </span>
    </div>
    """, unsafe_allow_html=True)

with tab2:
    c_left, c_right = st.columns([1, 1.3])

    with c_left:
        st.markdown("#### Tweet Count by Country")
        disp_geo = geo[geo["Country"] != "Other"].copy()
        disp_geo.index = range(1, len(disp_geo) + 1)
        disp_geo.index.name = "Rank"
        st.dataframe(disp_geo[["Country", "Tweet Count", "Percentage"]].rename(
            columns={"Percentage": "Share (%)"}
        ), use_container_width=True)

    with c_right:
        st.markdown("#### Top Countries — Horizontal Bar")
        top15 = geo[geo["Country"] != "Other"].head(12)
        fig_bar = px.bar(
            top15, x="Tweet Count", y="Country",
            orientation="h",
            color="Tweet Count",
            color_continuous_scale=["#064e3b", "#10b981", "#6ee7b7"],
            text="Tweet Count",
        )
        fig_bar.update_layout(
            paper_bgcolor="#0a0a0a", plot_bgcolor="#0a0a0a",
            font_color="#ffffff", showlegend=False,
            xaxis=dict(gridcolor="#333333", color="#ffffff"),
            yaxis=dict(gridcolor="#333333", color="#ffffff", autorange="reversed"),
            coloraxis_showscale=False,
            margin=dict(t=10, b=10),
        )
        fig_bar.update_traces(textposition="outside", textfont_color="#ffffff")
        st.plotly_chart(fig_bar, use_container_width=True)

with tab3:
    st.markdown("#### Positive Sentiment Rate by Country")
    top_countries = sent_piv.nlargest(12, "total")

    fig_sent = px.bar(
        top_countries, x="Country", y="pos_pct",
        color="pos_pct",
        color_continuous_scale=["#ef4444", "#f59e0b", "#10b981"],
        labels={"pos_pct": "Positive Sentiment (%)", "Country": ""},
        text="pos_pct",
    )
    fig_sent.update_layout(
        paper_bgcolor="#0a0a0a", plot_bgcolor="#0a0a0a",
        font_color="#ffffff", coloraxis_showscale=False,
        xaxis=dict(gridcolor="#333333", color="#ffffff", tickangle=-30),
        yaxis=dict(gridcolor="#333333", color="#ffffff"), margin=dict(t=10, b=60),
    )
    fig_sent.update_traces(texttemplate="%{text:.1f}%", textposition="outside", textfont_color="#ffffff")
    st.plotly_chart(fig_sent, use_container_width=True)

    st.markdown("#### Stacked Sentiment by Country")
    stacked = sent_by_country[sent_by_country["location"] != "Other"]
    fig_stk = px.bar(
        stacked, x="location", y="count", color="sentiment",
        color_discrete_map=COLORS,
        labels={"location": "Country", "count": "Tweets"},
    )
    fig_stk.update_layout(
        paper_bgcolor="#0a0a0a", plot_bgcolor="#0a0a0a",
        font_color="#ffffff",
        xaxis=dict(gridcolor="#333333", color="#ffffff", tickangle=-30),
        yaxis=dict(gridcolor="#333333", color="#ffffff"),
        legend=dict(font=dict(color="#ffffff")),
        margin=dict(t=10, b=60),
    )
    st.plotly_chart(fig_stk, use_container_width=True)
