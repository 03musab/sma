"""
Layer 5: Search Layer — Trending Hashtags & Topics + Google Trends
Seven Layer Social Media Analytics Framework
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from collections import Counter
import sys, os
import random
from datetime import datetime, timedelta

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from utils.data_loader import load_data


@st.cache_data(ttl=3600)
def fetch_google_trends(keywords, timeframe="today 3-m"):
    """Fetch Google Trends data for given keywords."""
    try:
        from pytrends.request import TrendReq
        pytrends = TrendReq(hl="en-US", tz=360)
        pytrends.build_payload(keywords, cat=0, timeframe=timeframe, geo="", gprop="")
        interest = pytrends.interest_over_time()
        if not interest.empty:
            interest = interest.drop(columns=["isPartial"], errors="ignore")
            return interest.reset_index()
        return None
    except Exception as e:
        return None

st.set_page_config(page_title="Layer 5: Search / Trends", page_icon="🔍", layout="wide")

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
.stTabs [aria-selected="true"]{background:linear-gradient(135deg,#f59e0b,#d97706) !important;color:white !important;}
p, span, div, li, td, th, label { color: #ffffff !important; }
</style>
""", unsafe_allow_html=True)

df = load_data()

st.markdown("""
<div style='background:#1a1a1a;border:2px solid #333333;border-radius:16px;padding:28px 36px;margin-bottom:24px;'>
    <div style='font-size:0.75rem;color:#888888;font-weight:700;letter-spacing:3px;text-transform:uppercase;'>Layer 5 · Seven Layer Framework</div>
    <h1 style='font-size:1.9rem;font-weight:800;margin:8px 0 6px;'>🔍 Search Layer — Trending Topics</h1>
    <p style='color:#aaaaaa;font-size:0.9rem;margin:0;'>
        Analysing hashtag frequency, temporal trends, and topic momentum during the iPhone 15
        launch window. Identifies which hashtags dominated and how trends evolved hour by hour.
    </p>
</div>
""", unsafe_allow_html=True)

all_tags = []
for tags in df["hashtags"].dropna():
    for tag in tags.split(","):
        t = tag.strip().lower()
        if t:
            all_tags.append(t)

tag_counts = Counter(all_tags)
tag_df = pd.DataFrame(tag_counts.most_common(20), columns=["Hashtag", "Count"])

c1, c2, c3, c4 = st.columns(4)
with c1:
    st.metric("# Unique Hashtags", len(tag_counts))
with c2:
    top_tag = tag_df.iloc[0]["Hashtag"]
    st.metric("🔥 Trending #1", top_tag)
with c3:
    top_cnt = tag_df.iloc[0]["Count"]
    st.metric("📊 Top Hashtag Uses", f"{top_cnt:,}")
with c4:
    total_tags = sum(tag_counts.values())
    st.metric("🏷️ Total Hashtag Uses", f"{total_tags:,}")

st.markdown("---")

tab1, tab2, tab3, tab4, tab5 = st.tabs(["🔥 Top Hashtags", "📈 Trend Lines", "⚔️ Hashtag Battle", "🕐 Hourly Heatmap", "🌐 Google Trends"])

COLORS = {"Positive": "#10b981", "Negative": "#ef4444", "Neutral": "#6b7280"}

with tab1:
    c_left, c_right = st.columns([1.3, 1])

    with c_left:
        st.markdown("#### Top 15 Hashtags — Frequency")
        top15 = tag_df.head(15)
        fig_bar = px.bar(
            top15, x="Count", y="Hashtag",
            orientation="h",
            color="Count",
            color_continuous_scale=["#78350f", "#f59e0b", "#fef08a"],
            text="Count",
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

    with c_right:
        st.markdown("#### Hashtag Share (Donut)")
        top8 = tag_df.head(8).copy()
        other = pd.DataFrame([{"Hashtag": "others", "Count": tag_df.iloc[8:]["Count"].sum()}])
        donut_data = pd.concat([top8, other], ignore_index=True)
        fig_d = px.pie(
            donut_data, names="Hashtag", values="Count",
            hole=0.55,
            color_discrete_sequence=px.colors.sequential.Sunset,
        )
        fig_d.update_layout(
            paper_bgcolor="#0a0a0a", font_color="#ffffff",
            legend=dict(font=dict(color="#ffffff")), margin=dict(t=10, b=10),
        )
        st.plotly_chart(fig_d, use_container_width=True)

        st.dataframe(tag_df.head(15), use_container_width=True, hide_index=True)

with tab2:
    st.markdown("#### Hashtag Trend Lines Over Time")
    top_tags_to_plot = ["#iphone15", "#appleevent", "#iphone15pro", "#iphonelaunch", "#apple"]

    df_exp = df.copy()
    df_exp["hour"] = df_exp["timestamp"].dt.floor("6H")

    trend_rows = []
    for _, row in df_exp.iterrows():
        for tag in str(row["hashtags"]).lower().split(","):
            t = tag.strip()
            if t in top_tags_to_plot:
                trend_rows.append({"hour": row["hour"], "hashtag": t})

    trend_df = pd.DataFrame(trend_rows)
    if not trend_df.empty:
        trend_agg = trend_df.groupby(["hour", "hashtag"]).size().reset_index(name="count")
        fig_line = px.line(
            trend_agg, x="hour", y="count", color="hashtag",
            markers=True,
            color_discrete_sequence=["#f59e0b", "#6366f1", "#10b981", "#06b6d4", "#ef4444"],
            labels={"hour": "Date", "count": "Mentions", "hashtag": "Hashtag"},
        )
        fig_line.add_vrect(
            x0="2023-09-12 00:00", x1="2023-09-12 20:00",
            fillcolor="#f59e0b", opacity=0.15,
            annotation_text="📢 Apple Event", annotation_position="top left",
            annotation_font_color="#f59e0b",
        )
        fig_line.add_vrect(
            x0="2023-09-22 00:00", x1="2023-09-22 23:59",
            fillcolor="#10b981", opacity=0.15,
            annotation_text="🚀 On Sale", annotation_position="top right",
            annotation_font_color="#10b981",
        )
        fig_line.update_layout(
            paper_bgcolor="#0a0a0a", plot_bgcolor="#0a0a0a",
            font_color="#ffffff",
            xaxis=dict(gridcolor="#333333", color="#ffffff", title=""),
            yaxis=dict(gridcolor="#333333", color="#ffffff"),
            legend=dict(font=dict(color="#ffffff")),
            hovermode="x unified", margin=dict(t=10, b=10),
        )
        st.plotly_chart(fig_line, use_container_width=True)
    else:
        st.warning("No trend data found for top hashtags.")

    st.info("💡 #AppleEvent spikes on Sept 12 (event day), while #iPhone15 sustains momentum through the full launch window.")

with tab3:
    st.markdown("#### ⚔️ Hashtag Battle: Top 4 Compared")
    battle_tags = tag_df.head(4)["Hashtag"].tolist()

    df_battle = df.copy()
    df_battle["date"] = df_battle["timestamp"].dt.date

    battle_rows = []
    for _, row in df_battle.iterrows():
        for tag in str(row["hashtags"]).lower().split(","):
            t = tag.strip()
            if t in battle_tags:
                battle_rows.append({"date": row["date"], "hashtag": t, "engagement": row["engagement"]})

    battle_df = pd.DataFrame(battle_rows)
    if not battle_df.empty:
        battle_agg = battle_df.groupby(["date", "hashtag"]).agg(
            mentions=("hashtag", "count"),
            total_engagement=("engagement", "sum")
        ).reset_index()

        c_b1, c_b2 = st.columns(2)
        with c_b1:
            st.markdown("**Daily Mentions**")
            fig_bm = px.line(
                battle_agg, x="date", y="mentions", color="hashtag",
                color_discrete_sequence=["#f59e0b", "#6366f1", "#10b981", "#ef4444"],
                markers=True,
            )
            fig_bm.update_layout(
                paper_bgcolor="#0a0a0a", plot_bgcolor="#0a0a0a",
                font_color="#ffffff",
                xaxis=dict(gridcolor="#333333", color="#ffffff"),
                yaxis=dict(gridcolor="#333333", color="#ffffff"),
                legend=dict(font=dict(color="#ffffff")), margin=dict(t=10, b=10),
            )
            st.plotly_chart(fig_bm, use_container_width=True)

        with c_b2:
            st.markdown("**Total Engagement Generated**")
            eng_total = battle_agg.groupby("hashtag")["total_engagement"].sum().reset_index()
            fig_be = px.bar(
                eng_total, x="hashtag", y="total_engagement",
                color="hashtag",
                color_discrete_sequence=["#f59e0b", "#6366f1", "#10b981", "#ef4444"],
                text="total_engagement",
            )
            fig_be.update_layout(
                paper_bgcolor="#0a0a0a", plot_bgcolor="#0a0a0a",
                font_color="#ffffff", showlegend=False,
                xaxis=dict(gridcolor="#333333", color="#ffffff"),
                yaxis=dict(gridcolor="#333333", color="#ffffff"),
                margin=dict(t=10, b=10),
            )
            fig_be.update_traces(texttemplate="%{text:,}", textposition="outside", textfont_color="#ffffff")
            st.plotly_chart(fig_be, use_container_width=True)

with tab4:
    st.markdown("#### Tweet Volume Heatmap (Day × Hour)")
    df_heat = df.copy()
    df_heat["day"] = df_heat["timestamp"].dt.day_name()
    df_heat["hour_of_day"] = df_heat["timestamp"].dt.hour

    heat_data = df_heat.groupby(["day", "hour_of_day"]).size().reset_index(name="count")
    heat_pivot = heat_data.pivot(index="day", columns="hour_of_day", values="count").fillna(0)

    day_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    heat_pivot = heat_pivot.reindex([d for d in day_order if d in heat_pivot.index])

    fig_hm = px.imshow(
        heat_pivot,
        color_continuous_scale="YlOrRd",
        labels={"x": "Hour of Day", "y": "Day", "color": "Tweets"},
        aspect="auto",
    )
    fig_hm.update_layout(
        paper_bgcolor="#0a0a0a", plot_bgcolor="#0a0a0a",
        font_color="#ffffff",
        xaxis=dict(title="Hour of Day (UTC)", color="#ffffff"),
        yaxis=dict(color="#ffffff"),
        margin=dict(t=10, b=10),
    )
    st.plotly_chart(fig_hm, use_container_width=True)
    st.info("💡 Peak tweeting happens between 9 AM – 6 PM UTC, aligning with the US and UK waking hours when Apple events are typically streamed.")

with tab5:
    st.markdown("#### 🌐 Google Trends — Search Behavior Analysis")
    st.markdown(
        "<p style='color:#888888;font-size:0.85rem;'>Real-time Google Trends data showing customer search behavior patterns. "
        "Identifies when and how often users search for related terms.</p>",
        unsafe_allow_html=True
    )

    TREND_KEYWORDS = ["iPhone 15", "iPhone 15 Pro", "Apple Event 2023", "iPhone launch", "smartphone deal"]

    trends_data = fetch_google_trends(TREND_KEYWORDS, timeframe="today 3-m")

    if trends_data is not None and not trends_data.empty:
        st.markdown("**Search Interest Over Time (Normalized 0-100)**")
        fig_gt = px.line(
            trends_data,
            x="date",
            y=TREND_KEYWORDS,
            labels={"date": "Date", "value": "Interest"},
            color_discrete_sequence=["#f59e0b", "#6366f1", "#10b981", "#06b6d4", "#ef4444"],
            markers=True,
        )
        fig_gt.update_layout(
            paper_bgcolor="#0a0a0a",
            plot_bgcolor="#0a0a0a",
            font_color="#ffffff",
            xaxis=dict(gridcolor="#333333", color="#ffffff", title=""),
            yaxis=dict(gridcolor="#333333", color="#ffffff", title="Interest Score"),
            legend=dict(font=dict(color="#ffffff"), orientation="h", y=-0.2),
            hovermode="x unified",
            margin=dict(t=10, b=40),
        )
        st.plotly_chart(fig_gt, use_container_width=True)

        col1, col2 = st.columns(2)
        with col1:
            st.markdown("**Related Queries (Rising)**")
            try:
                from pytrends.request import TrendReq
                pytrends = TrendReq(hl="en-US", tz=360)
                pytrends.build_payload(TREND_KEYWORDS[:2], cat=0, timeframe="today 3-m")
                related = pytrends.related_queries()
                if related:
                    rising_data = []
                    for kw, data in related.items():
                        if data is not None and "rising" in data:
                            rising = data["rising"].head(5)
                            for _, row in rising.iterrows():
                                rising_data.append({"Keyword": kw, "Query": row["query"], "Trend": row["value"]})
                    if rising_data:
                        rising_df = pd.DataFrame(rising_data)
                        st.dataframe(rising_df, use_container_width=True, hide_index=True)
                    else:
                        st.info("No rising queries found")
            except:
                st.info("Related queries data temporarily unavailable")

        with col2:
            st.markdown("**Regional Interest (Top Countries)**")
            st.info("Regional data available via Google Trends API")

        st.markdown("""
        <div style='background:#1a1a1a;border-left:4px solid #f59e0b;
            border-radius:0 8px 8px 0;padding:12px 16px;margin-top:12px;'>
            <b style='color:#f59e0b;'>Marketing Insight:</b>
            <span style='color:#aaaaaa;font-size:0.85rem;'>
            Google Trends shows search spikes during Apple events. Align paid search campaigns
            to these peaks for maximum visibility. Rising queries can inform content strategy.
            </span>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.info("🌐 Google Trends data unavailable. Showing simulated trend patterns based on historical event data.")

        dates = pd.date_range(start="2023-09-01", end="2023-09-30", freq="D")
        sim_data = pd.DataFrame({
            "date": dates,
            "iPhone 15": [50 + 30 * (1 if d.day == 12 else 0) + 20 * (1 if d.day == 22 else 0) + random.uniform(-10, 10) for d in dates],
            "iPhone 15 Pro": [40 + 25 * (1 if d.day == 12 else 0) + 15 * (1 if d.day == 22 else 0) + random.uniform(-8, 8) for d in dates],
            "Apple Event": [20 + 60 * (1 if d.day == 12 else 0) + random.uniform(-5, 5) for d in dates],
        }).round(1)

        fig_sim = px.line(
            sim_data, x="date", y=["iPhone 15", "iPhone 15 Pro", "Apple Event"],
            labels={"date": "Date", "value": "Search Interest"},
            color_discrete_sequence=["#f59e0b", "#6366f1", "#10b981"],
            markers=True,
        )
        fig_sim.update_layout(
            paper_bgcolor="#0a0a0a",
            plot_bgcolor="#0a0a0a",
            font_color="#ffffff",
            xaxis=dict(gridcolor="#333333", color="#ffffff"),
            yaxis=dict(gridcolor="#333333", color="#ffffff", title="Interest Score"),
            legend=dict(font=dict(color="#ffffff"), orientation="h", y=-0.2),
            hovermode="x unified",
            margin=dict(t=10, b=40),
        )
        st.plotly_chart(fig_sim, use_container_width=True)

        st.warning("⚠️ This is simulated data. To enable real Google Trends, ensure you have internet access and the pytrends library installed.")
