"""
Multi-Layer Social Media Analytics — Single Page Dashboard
iPhone 15 Launch Case Study · Seven Layer Framework
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from wordcloud import WordCloud
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import networkx as nx
from pyvis.network import Network
from collections import Counter
import tempfile, os, sys, re
import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from utils.data_loader import load_data
from utils.network import build_influence_graph, centrality_table

# ── Page Config ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="SMA Dashboard — iPhone 15 Launch",
    page_icon="📱",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── Global CSS ──────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&display=swap');

/* ── Reset & Base ── */
html, body, [class*="css"] { font-family: 'Inter', sans-serif !important; }

.stApp {
    background: #0a0a0a !important;
    color: #ffffff !important;
}

/* ── Hide Streamlit chrome ── */
#MainMenu, header[data-testid="stHeader"], footer,
[data-testid="stToolbar"], [data-testid="stDecoration"],
[data-testid="stSidebar"], [data-testid="collapsedControl"] {
    display: none !important;
    visibility: hidden !important;
}

/* ── Layout ── */
.block-container {
    padding-top: 2rem !important;
    padding-bottom: 3rem !important;
    max-width: 1400px !important;
}

/* ── Metric Cards ── */
[data-testid="metric-container"] {
    background: #1a1a1a !important;
    border: 1px solid #333333 !important;
    border-radius: 16px !important;
    padding: 18px 22px !important;
    box-shadow: 0 4px 24px rgba(0,0,0,0.5) !important;
}
[data-testid="metric-container"]:hover {
    border-color: #6366f1 !important;
    box-shadow: 0 8px 32px rgba(99,102,241,0.15) !important;
}
[data-testid="stMetricLabel"] {
    color: #6b7280 !important;
    font-size: 0.72rem !important;
    font-weight: 600 !important;
    text-transform: uppercase !important;
    letter-spacing: 0.08em !important;
}
[data-testid="stMetricValue"] {
    color: #ffffff !important;
    font-weight: 800 !important;
    font-size: 1.6rem !important;
    line-height: 1.2 !important;
}
[data-testid="stMetricDelta"] > div {
    font-size: 0.72rem !important;
    font-weight: 600 !important;
}

/* ── Headings ── */
h1, h2, h3, h4 { color: #ffffff !important; }

/* ── HR Divider ── */
hr {
    border: none !important;
    border-top: 2px solid #f3f4f6 !important;
    margin: 32px 0 !important;
}

/* ── Plotly chart containers ── */
.element-container:has(.js-plotly-plot) {
    background: #1a1a1a !important;
    border: 1px solid #333333 !important;
    border-radius: 14px !important;
    padding: 8px !important;
    box-shadow: 0 4px 20px rgba(0,0,0,0.3) !important;
}
.js-plotly-plot { border-radius: 10px !important; }

/* ── Matplotlib / pyplot containers (word cloud) ── */
.element-container:has([data-testid="stImage"]) > div,
.stImage {
    background: #1a1a1a !important;
    border: 1px solid #333333 !important;
    border-radius: 14px !important;
    overflow: hidden !important;
    box-shadow: 0 4px 20px rgba(0,0,0,0.3) !important;
}

/* ── Force dark bg on matplotlib figures ── */
.element-container canvas {
    background: #0a0a0a !important;
}

/* ── DataFrames ── */
[data-testid="stDataFrame"] {
    border-radius: 14px !important;
    overflow: hidden !important;
    border: 1px solid #333333 !important;
    box-shadow: 0 4px 20px rgba(0,0,0,0.3) !important;
}

/* ── Alerts / Info ── */
.stAlert, [data-testid="stNotification"] {
    border-radius: 12px !important;
    background: #1a1a1a !important;
    border: 1px solid #333333 !important;
}

/* ── Scrollbar ── */
::-webkit-scrollbar { width: 5px; height: 5px; }
::-webkit-scrollbar-track { background: #1a1a1a; }
::-webkit-scrollbar-thumb { background: #444444; border-radius: 4px; }
::-webkit-scrollbar-thumb:hover { background: #666666; }

/* ── All text white ── */
p, span, div, li, td, th, label, a {
    color: #ffffff !important;
}
</style>
""", unsafe_allow_html=True)

# ── Load Data ───────────────────────────────────────────────────────────────────
df = load_data()
COLORS = {"Positive": "#10b981", "Negative": "#ef4444", "Neutral": "#6b7280"}
LAYOUT_BASE = dict(
    paper_bgcolor="#0a0a0a",
    plot_bgcolor="#0a0a0a",
    font_color="#ffffff",
    margin=dict(t=20, b=10, l=10, r=10),
)

# ═══════════════════════════════════════════════════════════════════════════════
# HERO HEADER
# ═══════════════════════════════════════════════════════════════════════════════
st.markdown("""
<div style='
    background: #1a1a1a;
    border: 2px solid #333333;
    border-radius: 22px;
    padding: 36px 50px;
    margin-bottom: 28px;
    position: relative;
    overflow: hidden;
'>
    <div style='font-size:0.7rem;font-weight:700;color:#888888;letter-spacing:4px;text-transform:uppercase;margin-bottom:10px;'>
        📊 Social Media Analytics · Seven Layer Framework · Case Study
    </div>
    <h1 style='font-size:2.4rem;font-weight:900;margin:0 0 8px;color:#ffffff;'>
        iPhone 15 <span style='color:#6366f1;'>Launch Analytics</span> Dashboard
    </h1>
    <p style='color:#aaaaaa;font-size:0.95rem;margin:0;max-width:680px;line-height:1.7;'>
        A comprehensive multi-layer analysis of <b style='color:#ffffff;'>500 social media posts</b>
        collected during Apple's iPhone 15 launch window <b style='color:#ffffff;'>(Sept 12–22, 2023)</b>.
        Covering sentiment, network influence, engagement, geography, and trending topics.
    </p>
</div>
""", unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════════════════════
# GLOBAL KPIs
# ═══════════════════════════════════════════════════════════════════════════════
counts = df["sentiment"].value_counts()
pos_pct = round(counts.get("Positive", 0) / len(df) * 100, 1)
neg_pct = round(counts.get("Negative", 0) / len(df) * 100, 1)
df["engagement_rate"] = ((df["engagement"] / df["followers"].clip(lower=1)) * 100).round(2)

c1, c2, c3, c4, c5, c6 = st.columns(6)
with c1: st.metric("📊 Total Tweets", f"{len(df):,}")
with c2: st.metric("😊 Positive", f"{pos_pct}%", f"+{pos_pct - 33:.1f}% vs base")
with c3: st.metric("😤 Negative", f"{neg_pct}%")
with c4: st.metric("❤️ Total Engagement", f"{df['engagement'].sum():,}")
with c5: st.metric("🌍 Countries", f"{df['location'].nunique()}")
with c6: st.metric("🔥 Top Hashtag", "#iPhone15")

# ═══════════════════════════════════════════════════════════════════════════════
# LAYER CARDS
# ═══════════════════════════════════════════════════════════════════════════════
layer_meta = [
    ("#6366f1", "📝", "Layer 1 · Text", "Sentiment Analysis"),
    ("#8b5cf6", "🕸️", "Layer 2 · Network", "Influencer Mapping"),
    ("#06b6d4", "⚡", "Layer 3 · Action", "Engagement Metrics"),
    ("#10b981", "🌍", "Layer 4 · Location", "Geographic Spread"),
    ("#f59e0b", "🔍", "Layer 5 · Search", "Trending Topics"),
    ("#ec4899", "👤", "Layer 6 · Mobile", "User Profiles"),
    ("#ef4444", "💡", "Layer 7 · Hyper", "Hyper-local Intel"),
]
lc = st.columns(7)
for col, (color, icon, title, sub) in zip(lc, layer_meta):
    with col:
        st.markdown(f"""
        <div style='background:#1a1a1a;border:1px solid #333333;
            border-top:4px solid {color};border-radius:12px;padding:14px 12px;text-align:center;'>
            <div style='font-size:1.5rem;'>{icon}</div>
            <div style='font-size:0.6rem;font-weight:700;color:{color};letter-spacing:1px;text-transform:uppercase;margin-top:6px;'>{title}</div>
            <div style='font-size:0.75rem;font-weight:600;color:#ffffff;margin-top:3px;'>{sub}</div>
        </div>""", unsafe_allow_html=True)

st.markdown("---")

# ═══════════════════════════════════════════════════════════════════════════════
# ROW 1 — LAYER 1 (TEXT) + LAYER 2 (NETWORK)
# ═══════════════════════════════════════════════════════════════════════════════
st.markdown("""
<div style='display:flex;align-items:center;gap:10px;margin-bottom:16px;'>
    <span style='font-size:1.2rem;'>📝</span>
    <span style='font-size:1.1rem;font-weight:700;color:#ffffff;'>Layer 1 · Text — Sentiment Analysis</span>
    <span style='background:rgba(99,102,241,0.15);color:#6366f1;font-size:0.65rem;font-weight:700;
        padding:3px 10px;border-radius:50px;letter-spacing:1px;'>VADER · NLP</span>
</div>""", unsafe_allow_html=True)

r1c1, r1c2, r1c3 = st.columns([1, 1.2, 1.4])

with r1c1:
    # Pie chart
    pie_data = df["sentiment"].value_counts().reset_index()
    pie_data.columns = ["sentiment", "count"]
    fig_pie = px.pie(pie_data, names="sentiment", values="count",
                     color="sentiment", color_discrete_map=COLORS, hole=0.6)
    fig_pie.update_layout(**LAYOUT_BASE, height=260,
                          legend=dict(font=dict(color="#ffffff"), orientation="h", y=-0.1),
                          showlegend=True)
    fig_pie.update_traces(textfont_color="#ffffff", textfont_size=12)
    st.plotly_chart(fig_pie, use_container_width=True, key="pie")

with r1c2:
    # Sentiment over time
    df_t = df.copy()
    df_t["day"] = df_t["timestamp"].dt.date
    trend = df_t.groupby(["day", "sentiment"]).size().reset_index(name="count")
    fig_trend = px.area(trend, x="day", y="count", color="sentiment",
                        color_discrete_map=COLORS, line_group="sentiment")
    fig_trend.update_layout(**LAYOUT_BASE, height=260,
                            xaxis=dict(gridcolor="#333333", color="#ffffff", title=""),
                            yaxis=dict(gridcolor="#333333", color="#ffffff", title="Tweets"),
                            legend=dict(font=dict(color="#ffffff"), orientation="h", y=-0.15),
                            hovermode="x unified")
    fig_trend.add_vrect(x0="2023-09-12", x1="2023-09-13",
                        fillcolor="#ef4444", opacity=0.2,
                        annotation_text="📢 Event", annotation_font_color="#ef4444",
                        annotation_position="top left")
    fig_trend.add_vrect(x0="2023-09-22", x1="2023-09-23",
                        fillcolor="#10b981", opacity=0.2,
                        annotation_text="🚀 Sale", annotation_font_color="#10b981",
                        annotation_position="top right")
    st.plotly_chart(fig_trend, use_container_width=True, key="trend")

with r1c3:
    # Word cloud
    all_text = " ".join(df["tweet"].tolist())
    all_text = re.sub(r"http\S+", "", all_text)
    all_text = re.sub(r"[^\w\s#@]", "", all_text)
    wc = WordCloud(
        width=700, height=280,
        background_color="#0a0a0a",
        colormap="Blues",
        max_words=60, collocations=False,
    ).generate(all_text)
    fig_wc, ax = plt.subplots(figsize=(7, 2.8), facecolor="#0a0a0a")
    ax.imshow(wc, interpolation="bilinear")
    ax.axis("off")
    fig_wc.tight_layout(pad=0)
    st.pyplot(fig_wc)
    plt.close(fig_wc)

st.markdown("---")

# ═══════════════════════════════════════════════════════════════════════════════
# ROW 2 — LAYER 2 (NETWORK) + LAYER 3 (ACTION)
# ═══════════════════════════════════════════════════════════════════════════════
r2c1, r2c2 = st.columns([1.1, 1])

with r2c1:
    st.markdown("""
    <div style='display:flex;align-items:center;gap:10px;margin-bottom:12px;'>
        <span style='font-size:1.1rem;font-weight:700;color:#ffffff;'>🕸️ Layer 2 · Network — Influencer Analysis</span>
        <span style='background:rgba(139,92,246,0.15);color:#8b5cf6;font-size:0.65rem;font-weight:700;
            padding:3px 10px;border-radius:50px;letter-spacing:1px;'>NetworkX · Centrality</span>
    </div>""", unsafe_allow_html=True)

    G = build_influence_graph(df)
    ct = centrality_table(G)
    top10 = ct.head(10)

    fig_bc = px.bar(
        top10, x="Betweenness Centrality", y="Username",
        orientation="h",
        color="Betweenness Centrality",
        color_continuous_scale=["#e5e7eb", "#6366f1", "#1e1b4b"],
    )
    fig_bc.update_layout(**LAYOUT_BASE, height=320,
                         showlegend=False,
                         xaxis=dict(gridcolor="#333333", color="#ffffff"),
                         yaxis=dict(gridcolor="#333333", color="#ffffff", autorange="reversed"),
                         coloraxis_showscale=False)
    fig_bc.update_traces(texttemplate="%{x:.4f}", textposition="outside", textfont_color="#ffffff")
    st.plotly_chart(fig_bc, use_container_width=True, key="centrality")

    # Network insight box
    top_inf = ct.iloc[0]["Username"]
    st.markdown(f"""
    <div style='background:#1a1a1a;border-left:4px solid #8b5cf6;
        border-radius:0 8px 8px 0;padding:10px 14px;margin-top:-8px;'>
        <span style='font-size:0.8rem;color:#ffffff;'>
        🔑 <b style='color:#8b5cf6;'>@{top_inf}</b> has the highest betweenness centrality —
        acting as the key bridge in the iPhone 15 discussion network.
        </span>
    </div>""", unsafe_allow_html=True)

with r2c2:
    st.markdown("""
    <div style='display:flex;align-items:center;gap:10px;margin-bottom:12px;'>
        <span style='font-size:1.1rem;font-weight:700;color:#ffffff;'>⚡ Layer 3 · Action — Engagement Metrics</span>
        <span style='background:rgba(6,182,212,0.15);color:#06b6d4;font-size:0.65rem;font-weight:700;
            padding:3px 10px;border-radius:50px;letter-spacing:1px;'>Likes · Retweets · Comments</span>
    </div>""", unsafe_allow_html=True)

    eng_by_sent = df.groupby("sentiment")[["likes", "retweets", "comments"]].mean().reset_index()
    fig_eng = px.bar(
        eng_by_sent.melt(id_vars="sentiment", var_name="Type", value_name="Average"),
        x="sentiment", y="Average", color="Type",
        barmode="group",
        color_discrete_sequence=["#ef4444", "#06b6d4", "#f59e0b"],
    )
    fig_eng.update_layout(**LAYOUT_BASE, height=230,
                          xaxis=dict(gridcolor="#333333", color="#ffffff", title=""),
                          yaxis=dict(gridcolor="#333333", color="#ffffff", title="Avg Count"),
                          legend=dict(font=dict(color="#ffffff"), orientation="h", y=-0.15))
    st.plotly_chart(fig_eng, use_container_width=True, key="eng_bar")

    st.markdown(f"""
    <div style='display:flex;gap:8px;margin-top:6px;'>
        <div style='flex:1;background:#1a1a1a;border:2px solid #333333;
            border-radius:10px;padding:10px 14px;text-align:center;'>
            <div style='font-size:0.65rem;color:#ef4444;font-weight:700;text-transform:uppercase;letter-spacing:1px;'>❤️ Likes</div>
            <div style='font-size:1.05rem;font-weight:800;color:#ffffff;margin-top:3px;'>{df['likes'].sum():,}</div>
        </div>
        <div style='flex:1;background:#1a1a1a;border:2px solid #333333;
            border-radius:10px;padding:10px 14px;text-align:center;'>
            <div style='font-size:0.65rem;color:#06b6d4;font-weight:700;text-transform:uppercase;letter-spacing:1px;'>🔁 Retweets</div>
            <div style='font-size:1.05rem;font-weight:800;color:#ffffff;margin-top:3px;'>{df['retweets'].sum():,}</div>
        </div>
        <div style='flex:1;background:#1a1a1a;border:2px solid #333333;
            border-radius:10px;padding:10px 14px;text-align:center;'>
            <div style='font-size:0.65rem;color:#f59e0b;font-weight:700;text-transform:uppercase;letter-spacing:1px;'>💬 Comments</div>
            <div style='font-size:1.05rem;font-weight:800;color:#ffffff;margin-top:3px;'>{df['comments'].sum():,}</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("---")

# ═══════════════════════════════════════════════════════════════════════════════
# ROW 3 — LAYER 4 (LOCATION) + LAYER 5 (SEARCH)
# ═══════════════════════════════════════════════════════════════════════════════
r3c1, r3c2 = st.columns([1.3, 1])

with r3c1:
    st.markdown("""
    <div style='display:flex;align-items:center;gap:10px;margin-bottom:12px;'>
        <span style='font-size:1.1rem;font-weight:700;color:#ffffff;'>🌍 Layer 4 · Location — Geographic Analysis</span>
        <span style='background:rgba(16,185,129,0.15);color:#10b981;font-size:0.65rem;font-weight:700;
            padding:3px 10px;border-radius:50px;letter-spacing:1px;'>Geo · Heatmap</span>
    </div>""", unsafe_allow_html=True)

    COUNTRY_COORDS = {
        "United States": (37.09, -95.71), "India": (20.59, 78.96),
        "United Kingdom": (55.37, -3.44), "Germany": (51.16, 10.45),
        "Australia": (-25.27, 133.77), "Canada": (56.13, -106.35),
        "France": (46.22, 2.21), "Japan": (36.20, 138.25),
        "UAE": (23.42, 53.84), "Brazil": (-14.23, -51.92),
        "South Korea": (35.90, 127.76), "Mexico": (23.63, -102.55),
        "Singapore": (1.35, 103.82), "South Africa": (-30.56, 22.94),
        "Pakistan": (30.37, 69.34), "Other": (20.00, 0.00),
    }
    geo = df["location"].value_counts().reset_index()
    geo.columns = ["Country", "Tweet Count"]
    geo["lat"] = geo["Country"].map(lambda c: COUNTRY_COORDS.get(c, (0, 0))[0])
    geo["lon"] = geo["Country"].map(lambda c: COUNTRY_COORDS.get(c, (0, 0))[1])
    geo["Percentage"] = (geo["Tweet Count"] / len(df) * 100).round(1)
    geo_plot = geo[geo["Country"] != "Other"].copy()

    fig_map = px.scatter_geo(
        geo_plot, lat="lat", lon="lon",
        size="Tweet Count", color="Tweet Count",
        hover_name="Country",
        hover_data={"Tweet Count": True, "Percentage": True, "lat": False, "lon": False},
        color_continuous_scale=["#064e3b", "#10b981", "#6ee7b7"],
        size_max=45, projection="natural earth",
    )
    fig_map.update_layout(
        paper_bgcolor="#0a0a0a", font_color="#ffffff",
        geo=dict(
            bgcolor="#0a0a0a", landcolor="#1a1a1a", oceancolor="#0a0a0a",
            showocean=True, showland=True, lakecolor="#0a0a0a", showlakes=True,
            countrycolor="#333333", showcountries=True,
            coastlinecolor="#333333", showcoastlines=True, framecolor="#333333",
        ),
        coloraxis_colorbar=dict(
            title="Tweets", tickfont=dict(color="#ffffff"), titlefont=dict(color="#ffffff"),
            len=0.6, thickness=12,
        ),
        margin=dict(t=0, b=0, l=0, r=0), height=340,
    )
    st.plotly_chart(fig_map, use_container_width=True, key="geo_map")

with r3c2:
    st.markdown("""
    <div style='display:flex;align-items:center;gap:10px;margin-bottom:12px;'>
        <span style='font-size:1.1rem;font-weight:700;color:#ffffff;'>🔍 Layer 5 · Search — Trending Topics</span>
        <span style='background:rgba(245,158,11,0.15);color:#f59e0b;font-size:0.65rem;font-weight:700;
            padding:3px 10px;border-radius:50px;letter-spacing:1px;'>Hashtags · Trends</span>
    </div>""", unsafe_allow_html=True)

    all_tags = []
    for tags in df["hashtags"].dropna():
        for tag in tags.split(","):
            t = tag.strip()
            if t:
                all_tags.append(t)
    tag_counts = Counter(all_tags)
    tag_df = pd.DataFrame(tag_counts.most_common(10), columns=["Hashtag", "Count"])

    fig_tags = px.bar(
        tag_df, x="Count", y="Hashtag", orientation="h",
        color="Count",
        color_continuous_scale=["#78350f", "#f59e0b", "#fef08a"],
        text="Count",
    )
    fig_tags.update_layout(**LAYOUT_BASE, height=220,
                           showlegend=False, coloraxis_showscale=False,
                           xaxis=dict(gridcolor="#333333", color="#ffffff"),
                           yaxis=dict(gridcolor="#333333", color="#ffffff", autorange="reversed"))
    fig_tags.update_traces(textposition="outside", textfont_color="#ffffff")
    st.plotly_chart(fig_tags, use_container_width=True, key="hashtags")

    top3_tags = [t.lower() for t in tag_df.head(3)["Hashtag"].tolist()]
    df_exp = df.copy()
    df_exp["day"] = df_exp["timestamp"].dt.date
    trend_rows = []
    for _, row in df_exp.iterrows():
        for tag in str(row["hashtags"]).lower().split(","):
            t = tag.strip()
            if t in top3_tags:
                trend_rows.append({"day": row["day"], "hashtag": t})
    if trend_rows:
        tdf = pd.DataFrame(trend_rows)
        tagg = tdf.groupby(["day", "hashtag"]).size().reset_index(name="count")
        fig_tl = px.line(tagg, x="day", y="count", color="hashtag",
                         markers=True,
                         color_discrete_sequence=["#f59e0b", "#6366f1", "#10b981"])
        fig_tl.update_layout(**LAYOUT_BASE, height=140,
                             xaxis=dict(gridcolor="#333333", color="#ffffff", title=""),
                             yaxis=dict(gridcolor="#333333", color="#ffffff", title=""),
                             legend=dict(font=dict(color="#ffffff"), orientation="h", y=-0.25),
                             hovermode="x unified")
        st.plotly_chart(fig_tl, use_container_width=True, key="tag_trend")

st.markdown("---")

# ═══════════════════════════════════════════════════════════════════════════════
# ROW 4 — LAYER 6 (USER PROFILES) + LAYER 7 (HYPER-LOCAL) + TOP TWEETS
# ═══════════════════════════════════════════════════════════════════════════════
r4c1, r4c2, r4c3 = st.columns([1, 1, 1.2])

with r4c1:
    st.markdown("""
    <div style='display:flex;align-items:center;gap:10px;margin-bottom:12px;'>
        <span style='font-size:1rem;font-weight:700;color:#ffffff;'>👤 Layer 6 · Mobile/User Profiles</span>
    </div>""", unsafe_allow_html=True)

    df["tier"] = pd.cut(
        df["followers"],
        bins=[0, 1000, 10000, 100000, 1000000, float("inf")],
        labels=["Nano\n(<1K)", "Micro\n(1K–10K)", "Mid\n(10K–100K)", "Macro\n(100K–1M)", "Mega\n(>1M)"]
    )
    tier_counts = df["tier"].value_counts().sort_index().reset_index()
    tier_counts.columns = ["Tier", "Count"]
    fig_tier = px.bar(
        tier_counts, x="Tier", y="Count",
        color="Count",
        color_continuous_scale=["#1a1a1a", "#ec4899", "#f9a8d4"],
        text="Count",
    )
    fig_tier.update_layout(**LAYOUT_BASE, height=250,
                           coloraxis_showscale=False,
                           xaxis=dict(gridcolor="#333333", color="#ffffff", title="User Tier"),
                           yaxis=dict(gridcolor="#333333", color="#ffffff", title=""))
    fig_tier.update_traces(textposition="outside", textfont_color="#ffffff")
    st.plotly_chart(fig_tier, use_container_width=True, key="tiers")

    inf_avg = df[df["is_influencer"] == True]["engagement"].mean()
    reg_avg = df[df["is_influencer"] == False]["engagement"].mean()
    fig_cmp = go.Figure(go.Bar(
        x=["Influencers", "Regular Users"],
        y=[inf_avg, reg_avg],
        marker_color=["#ec4899", "#6b7280"],
        text=[f"{inf_avg:,.0f}", f"{reg_avg:,.0f}"],
        textposition="outside",
        textfont=dict(color="#ffffff"),
    ))
    fig_cmp.update_layout(**LAYOUT_BASE, height=130,
                          xaxis=dict(gridcolor="#333333", color="#ffffff"),
                          yaxis=dict(gridcolor="#333333", color="#ffffff", title="Avg Engagement"))
    st.plotly_chart(fig_cmp, use_container_width=True, key="inf_cmp")

with r4c2:
    st.markdown("""
    <div style='display:flex;align-items:center;gap:10px;margin-bottom:12px;'>
        <span style='font-size:1rem;font-weight:700;color:#ffffff;'>💡 Layer 7 · Hyper-local Intel</span>
    </div>""", unsafe_allow_html=True)

    df_heat = df.copy()
    df_heat["day"] = df_heat["timestamp"].dt.day_name()
    df_heat["hour"] = df_heat["timestamp"].dt.hour
    heat = df_heat.groupby(["day", "hour"]).size().reset_index(name="count")
    heat_piv = heat.pivot(index="day", columns="hour", values="count").fillna(0)
    day_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    heat_piv = heat_piv.reindex([d for d in day_order if d in heat_piv.index])

    fig_hm = px.imshow(
        heat_piv,
        color_continuous_scale=[
            [0.0, "#0a0a0a"], [0.3, "#1e3a5f"], [0.6, "#3b82f6"],
            [0.8, "#6366f1"], [1.0, "#a78bfa"]
        ],
        labels={"x": "Hour (UTC)", "y": "Day", "color": "Tweets"},
        aspect="auto",
    )
    fig_hm.update_layout(**LAYOUT_BASE, height=250,
                         coloraxis_colorbar=dict(
                             tickfont=dict(color="#ffffff"),
                             titlefont=dict(color="#ffffff"),
                             len=0.7, thickness=10,
                         ))
    st.plotly_chart(fig_hm, use_container_width=True, key="heatmap")

    sample = df.sample(min(200, len(df)), random_state=1)
    fig_sc = px.scatter(sample, x="followers", y="engagement_rate",
                        color="sentiment", size_max=8,
                        color_discrete_map=COLORS, log_x=True,
                        opacity=0.65,
                        labels={"followers": "Followers (log)", "engagement_rate": "Eng. Rate %"})
    fig_sc.update_layout(**LAYOUT_BASE, height=140,
                         xaxis=dict(gridcolor="#333333", color="#ffffff"),
                         yaxis=dict(gridcolor="#333333", color="#ffffff"),
                         legend=dict(font=dict(color="#ffffff"), orientation="h", y=-0.3))
    st.plotly_chart(fig_sc, use_container_width=True, key="scatter")

with r4c3:
    st.markdown("""
    <div style='display:flex;align-items:center;gap:10px;margin-bottom:12px;'>
        <span style='font-size:1rem;font-weight:700;color:#ffffff;'>🏆 Top Engaging Tweets</span>
    </div>""", unsafe_allow_html=True)

    top5 = df.nlargest(5, "engagement").reset_index(drop=True)
    for i, row in top5.iterrows():
        color = COLORS.get(row["sentiment"], "#666")
        st.markdown(f"""
        <div style='background:#1a1a1a;border:2px solid #333333;
            border-left:4px solid {color};border-radius:10px;padding:12px 14px;margin-bottom:8px;'>
            <div style='font-size:0.68rem;font-weight:700;color:{color};text-transform:uppercase;'>
                #{i+1} · {row["sentiment"]} · @{row["username"]}
            </div>
            <div style='color:#ffffff;font-size:0.82rem;margin:5px 0;line-height:1.45;'>
                "{str(row["tweet"])[:130]}{'...' if len(str(row["tweet"])) > 130 else ''}"
            </div>
            <div style='color:#888888;font-size:0.72rem;'>
                ❤️ {int(row["likes"]):,} &nbsp;·&nbsp; 🔁 {int(row["retweets"]):,}
                &nbsp;·&nbsp; 💬 {int(row["comments"]):,}
                &nbsp;·&nbsp; ⚡ <b style='color:#06b6d4;'>{int(row["engagement"]):,}</b>
            </div>
        </div>
        """, unsafe_allow_html=True)

st.markdown("---")

# ═══════════════════════════════════════════════════════════════════════════════
# KEY INSIGHT BANNER
# ═══════════════════════════════════════════════════════════════════════════════
st.markdown(f"""
<div style='
    background: #1a1a1a;
    border: 2px solid #333333;
    border-radius: 14px;
    padding: 22px 30px;
'>

<div style='text-align:center;color:#888888;font-size:0.75rem;margin-top:18px;'>
    Multi-Layer Social Media Analytics · iPhone 15 Case Study · Seven Layer Framework · Data: Sept 12–22, 2023
</div>
""", unsafe_allow_html=True)
