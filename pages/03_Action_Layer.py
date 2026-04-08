"""
Layer 3: Action Layer — Engagement Metrics
Seven Layer Social Media Analytics Framework
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np
import sys, os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from utils.data_loader import load_data

st.set_page_config(page_title="Layer 3: Engagement", page_icon="⚡", layout="wide")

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
.stTabs [aria-selected="true"]{background:linear-gradient(135deg,#06b6d4,#0891b2) !important;color:white !important;}
p, span, div, li, td, th, label { color: #ffffff !important; }
</style>
""", unsafe_allow_html=True)

df = load_data()
df["engagement_rate"] = ((df["engagement"] / df["followers"].clip(lower=1)) * 100).round(2)

st.markdown("""
<div style='background:#1a1a1a;border:2px solid #333333;border-radius:16px;padding:28px 36px;margin-bottom:24px;'>
    <div style='font-size:0.75rem;color:#888888;font-weight:700;letter-spacing:3px;text-transform:uppercase;'>Layer 3 · Seven Layer Framework</div>
    <h1 style='font-size:1.9rem;font-weight:800;margin:8px 0 6px;'>⚡ Action Layer — Engagement Metrics</h1>
    <p style='color:#aaaaaa;font-size:0.9rem;margin:0;'>
        Quantifying user interactions — likes ❤️, retweets 🔁, and comments 💬 — to identify
        the most engaging content and understand what drives social media activity during a product launch.
    </p>
</div>
""", unsafe_allow_html=True)

c1, c2, c3, c4, c5 = st.columns(5)
with c1:
    st.metric("❤️ Total Likes", f"{df['likes'].sum():,}")
with c2:
    st.metric("🔁 Total Retweets", f"{df['retweets'].sum():,}")
with c3:
    st.metric("💬 Total Comments", f"{df['comments'].sum():,}")
with c4:
    st.metric("⚡ Total Engagement", f"{df['engagement'].sum():,}")
with c5:
    avg_er = df["engagement_rate"].median()
    st.metric("📈 Median Eng. Rate", f"{avg_er:.2f}%")

st.markdown("---")

tab1, tab2, tab3, tab4 = st.tabs(["🏆 Top Posts", "📊 Engagement Breakdown", "📈 Scatter Analysis", "📅 Engagement Timeline"])

COLORS = {"Positive": "#10b981", "Negative": "#ef4444", "Neutral": "#6b7280"}

with tab1:
    st.markdown("#### 🏆 Top 10 Most Engaging Tweets")
    top10 = df.nlargest(10, "engagement")[
        ["username", "tweet", "sentiment", "likes", "retweets", "comments", "engagement", "followers"]
    ].copy()
    top10["engagement_rate"] = ((top10["engagement"] / top10["followers"].clip(lower=1)) * 100).round(2)

    for i, row in top10.reset_index().iterrows():
        sent_color = COLORS.get(row["sentiment"], "#666")
        st.markdown(f"""
        <div style='background:#1a1a1a;border:1px solid #333333;
            border-left:3px solid {sent_color};border-radius:10px;padding:14px 18px;margin-bottom:10px;'>
            <div style='display:flex;justify-content:space-between;align-items:flex-start;'>
                <div style='flex:1;'>
                    <span style='font-size:0.7rem;color:{sent_color};font-weight:700;text-transform:uppercase;'>#{i+1} · {row["sentiment"]}</span>
                    <div style='color:#ffffff;font-size:0.9rem;margin:4px 0 8px;line-height:1.5;'>"{row["tweet"][:150]}{'...' if len(row["tweet"])>150 else ''}"</div>
                    <span style='color:#888888;font-size:0.8rem;'>@{row["username"]}</span>
                </div>
                <div style='text-align:right;min-width:200px;margin-left:20px;'>
                    <div style='font-size:0.8rem;color:#888888;'>
                        ❤️ {int(row["likes"]):,} &nbsp;|&nbsp; 🔁 {int(row["retweets"]):,} &nbsp;|&nbsp; 💬 {int(row["comments"]):,}
                    </div>
                    <div style='font-size:1rem;font-weight:700;color:#06b6d4;margin-top:4px;'>
                        ⚡ {int(row["engagement"]):,} total
                    </div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

with tab2:
    st.markdown("#### Engagement Breakdown by Sentiment")
    c_l, c_r = st.columns(2)

    with c_l:
        eng_by_sent = df.groupby("sentiment")[["likes", "retweets", "comments"]].mean().reset_index()
        fig_grp = px.bar(
            eng_by_sent.melt(id_vars="sentiment", var_name="Type", value_name="Average"),
            x="sentiment", y="Average", color="Type",
            barmode="group",
            color_discrete_sequence=["#ef4444", "#06b6d4", "#f59e0b"],
            labels={"sentiment": "Sentiment", "Average": "Average Count"},
        )
        fig_grp.update_layout(
            paper_bgcolor="#0a0a0a", plot_bgcolor="#0a0a0a",
            font_color="#ffffff",
            xaxis=dict(gridcolor="#333333", color="#ffffff"),
            yaxis=dict(gridcolor="#333333", color="#ffffff"),
            legend=dict(font=dict(color="#ffffff")), margin=dict(t=10, b=10),
        )
        st.plotly_chart(fig_grp, use_container_width=True)

    with c_r:
        fig_box = px.box(
            df, x="sentiment", y="engagement_rate",
            color="sentiment",
            color_discrete_map=COLORS,
            labels={"sentiment": "Sentiment", "engagement_rate": "Engagement Rate (%)"},
        )
        fig_box.update_layout(
            paper_bgcolor="#0a0a0a", plot_bgcolor="#0a0a0a",
            font_color="#ffffff", showlegend=False,
            xaxis=dict(gridcolor="#333333", color="#ffffff"),
            yaxis=dict(gridcolor="#333333", color="#ffffff"),
            margin=dict(t=10, b=10),
        )
        st.plotly_chart(fig_box, use_container_width=True)

    st.markdown("#### Total Engagement Composition")
    totals = {
        "Likes ❤️": df["likes"].sum(),
        "Retweets 🔁": df["retweets"].sum(),
        "Comments 💬": df["comments"].sum(),
    }
    fig_donut = px.pie(
        names=list(totals.keys()), values=list(totals.values()),
        hole=0.6,
        color_discrete_sequence=["#ef4444", "#06b6d4", "#f59e0b"],
    )
    fig_donut.update_layout(
        paper_bgcolor="#0a0a0a", font_color="#ffffff",
        legend=dict(font=dict(color="#ffffff")), margin=dict(t=10, b=10),
    )
    st.plotly_chart(fig_donut, use_container_width=True)

with tab3:
    st.markdown("#### Followers vs Engagement Rate (Scatter)")
    sample = df.sample(min(300, len(df)), random_state=42)
    fig_sc = px.scatter(
        sample, x="followers", y="engagement_rate",
        color="sentiment", size="engagement",
        color_discrete_map=COLORS,
        log_x=True,
        hover_data=["username", "likes", "retweets"],
        labels={"followers": "Followers (log)", "engagement_rate": "Engagement Rate (%)"},
        opacity=0.75,
    )
    fig_sc.update_layout(
        paper_bgcolor="#0a0a0a", plot_bgcolor="#0a0a0a",
        font_color="#ffffff",
        xaxis=dict(gridcolor="#333333", color="#ffffff"),
        yaxis=dict(gridcolor="#333333", color="#ffffff"),
        legend=dict(font=dict(color="#ffffff")), margin=dict(t=10, b=10),
    )
    st.plotly_chart(fig_sc, use_container_width=True)
    st.info("💡 Smaller accounts often have higher engagement rates than mega-influencers — they have more engaged, niche audiences.")

with tab4:
    st.markdown("#### Total Engagement Over Time (Daily)")
    df_tl = df.copy()
    df_tl["date"] = df_tl["timestamp"].dt.date
    daily = df_tl.groupby("date")[["likes", "retweets", "comments", "engagement"]].sum().reset_index()

    fig_area = go.Figure()
    for col, color in [("likes", "#ef4444"), ("retweets", "#06b6d4"), ("comments", "#f59e0b")]:
        fig_area.add_trace(go.Scatter(
            x=daily["date"], y=daily[col],
            name=col.title(), stackgroup="one",
            line=dict(color=color), fillcolor=color + "4D",
        ))
    fig_area.update_layout(
        paper_bgcolor="#0a0a0a", plot_bgcolor="#0a0a0a",
        font_color="#ffffff",
        xaxis=dict(gridcolor="#333333", color="#ffffff", title=""),
        yaxis=dict(gridcolor="#333333", color="#ffffff", title="Engagement"),
        legend=dict(font=dict(color="#ffffff")),
        hovermode="x unified", margin=dict(t=10, b=10),
    )
    st.plotly_chart(fig_area, use_container_width=True)
