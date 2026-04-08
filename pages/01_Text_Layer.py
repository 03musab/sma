"""
Layer 1: Text Layer — Sentiment Analysis
Seven Layer Social Media Analytics Framework
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from wordcloud import WordCloud
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use("Agg")
import sys, os, re
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from utils.data_loader import load_data

st.set_page_config(page_title="Layer 1: Text Analysis", page_icon="📝", layout="wide")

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
.stTabs [aria-selected="true"]{background:linear-gradient(135deg,#6366f1,#8b5cf6) !important;color:white !important;}
p, span, div, li, td, th, label { color: #ffffff !important; }
.stDataFrame { background: #1a1a1a !important; }
</style>
""", unsafe_allow_html=True)

df = load_data()

st.markdown("""
<div style='background:#1a1a1a;border:2px solid #333333;border-radius:16px;padding:28px 36px;margin-bottom:24px;'>
    <div style='font-size:0.75rem;color:#888888;font-weight:700;letter-spacing:3px;text-transform:uppercase;'>Layer 1 · Seven Layer Framework</div>
    <h1 style='font-size:1.9rem;font-weight:800;margin:8px 0 6px;'>📝 Text Layer — Sentiment Analysis</h1>
    <p style='color:#aaaaaa;font-size:0.9rem;margin:0;'>
        Using VADER (Valence Aware Dictionary and sEntiment Reasoner) to classify tweets about the iPhone 15 launch
        as Positive, Negative, or Neutral — and extract key linguistic patterns.
    </p>
</div>
""", unsafe_allow_html=True)

counts = df["sentiment"].value_counts()
col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric("Total Tweets", f"{len(df):,}")
with col2:
    v = counts.get("Positive", 0)
    st.metric("😊 Positive", f"{v:,}", f"{v/len(df)*100:.1f}%")
with col3:
    v = counts.get("Negative", 0)
    st.metric("😤 Negative", f"{v:,}", f"-{v/len(df)*100:.1f}%", delta_color="inverse")
with col4:
    v = counts.get("Neutral", 0)
    st.metric("😐 Neutral", f"{v:,}", f"{v/len(df)*100:.1f}%")

st.markdown("---")

tab1, tab2, tab3, tab4 = st.tabs(["📊 Distribution", "☁️ Word Clouds", "📈 Sentiment Over Time", "🗃️ Tweet Table"])

COLORS = {"Positive": "#10b981", "Negative": "#ef4444", "Neutral": "#6b7280"}

with tab1:
    c1, c2 = st.columns(2)

    with c1:
        st.markdown("#### Sentiment Distribution")
        pie_data = df["sentiment"].value_counts().reset_index()
        pie_data.columns = ["sentiment", "count"]
        fig = px.pie(
            pie_data, names="sentiment", values="count",
            color="sentiment",
            color_discrete_map=COLORS,
            hole=0.55,
        )
        fig.update_layout(
            paper_bgcolor="#0a0a0a",
            plot_bgcolor="#0a0a0a",
            font_color="#ffffff",
            legend=dict(font=dict(color="#ffffff")),
            margin=dict(t=10, b=10),
        )
        fig.update_traces(textfont_color="#ffffff", textfont_size=13)
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        st.markdown("#### Sentiment Count (Bar Chart)")
        bar_data = df["sentiment"].value_counts().reset_index()
        bar_data.columns = ["Sentiment", "Count"]
        fig2 = px.bar(
            bar_data, x="Sentiment", y="Count",
            color="Sentiment",
            color_discrete_map=COLORS,
            text="Count",
        )
        fig2.update_layout(
            paper_bgcolor="#0a0a0a",
            plot_bgcolor="#0a0a0a",
            font_color="#ffffff",
            showlegend=False,
            xaxis=dict(gridcolor="#333333", color="#ffffff", title=""),
            yaxis=dict(gridcolor="#333333", color="#ffffff"),
            margin=dict(t=10, b=10),
        )
        fig2.update_traces(textposition="outside", textfont_color="#ffffff")
        st.plotly_chart(fig2, use_container_width=True)

    st.markdown("#### VADER Compound Score Distribution")
    fig3 = px.histogram(
        df, x="compound_score", color="sentiment",
        color_discrete_map=COLORS, nbins=50,
        labels={"compound_score": "Compound Score", "count": "Number of Tweets"},
    )
    fig3.add_vline(x=0.05, line_dash="dash", line_color="#6366f1", annotation_text="Positive threshold", annotation_font_color="#6366f1")
    fig3.add_vline(x=-0.05, line_dash="dash", line_color="#f59e0b", annotation_text="Negative threshold", annotation_font_color="#f59e0b")
    fig3.update_layout(
        paper_bgcolor="#0a0a0a", plot_bgcolor="#0a0a0a",
        font_color="#ffffff",
        xaxis=dict(gridcolor="#333333", color="#ffffff"),
        yaxis=dict(gridcolor="#333333", color="#ffffff"),
        margin=dict(t=10, b=10),
    )
    st.plotly_chart(fig3, use_container_width=True)

with tab2:
    st.markdown("#### Word Clouds by Sentiment Class")
    wc_cols = st.columns(3)
    sentiments = ["Positive", "Negative", "Neutral"]
    wc_colors = {
        "Positive": lambda *args, **kwargs: (16, 185, 129),
        "Negative": lambda *args, **kwargs: (239, 68, 68),
        "Neutral":  lambda *args, **kwargs: (107, 114, 128),
    }
    bg_colors = {"Positive": "#0a0a0a", "Negative": "#0a0a0a", "Neutral": "#0a0a0a"}

    for col, sent in zip(wc_cols, sentiments):
        with col:
            subset = df[df["sentiment"] == sent]["tweet"]
            text = " ".join(subset.tolist())
            text = re.sub(r"http\S+", "", text)
            text = re.sub(r"[^\w\s#@]", "", text)
            wc = WordCloud(
                width=600, height=350,
                background_color=bg_colors[sent],
                color_func=wc_colors[sent],
                max_words=80,
                font_path=None,
                collocations=False,
            ).generate(text)
            fig_wc, ax = plt.subplots(figsize=(6, 3.5), facecolor="#0a0a0a")
            ax.imshow(wc, interpolation="bilinear")
            ax.axis("off")
            ax.set_title(f"{sent} Tweets", color="#ffffff", fontsize=12, pad=10)
            fig_wc.tight_layout(pad=0)
            st.pyplot(fig_wc)
            plt.close(fig_wc)
            count = len(subset)
            st.markdown(
                f"<div style='text-align:center;color:{list(COLORS.values())[sentiments.index(sent)]};font-weight:600;margin-top:4px;'>{count} tweets</div>",
                unsafe_allow_html=True
            )

with tab3:
    st.markdown("#### Sentiment Trend Over Time (Hourly)")
    df_time = df.copy()
    df_time["hour"] = df_time["timestamp"].dt.floor("H")
    trend = df_time.groupby(["hour", "sentiment"]).size().reset_index(name="count")

    fig_t = px.line(
        trend, x="hour", y="count", color="sentiment",
        color_discrete_map=COLORS,
        markers=True,
        labels={"hour": "Date & Time", "count": "Tweet Count"},
    )
    fig_t.update_layout(
        paper_bgcolor="#0a0a0a", plot_bgcolor="#0a0a0a",
        font_color="#ffffff",
        xaxis=dict(gridcolor="#333333", color="#ffffff", title=""),
        yaxis=dict(gridcolor="#333333", color="#ffffff"),
        legend=dict(font=dict(color="#ffffff")),
        hovermode="x unified",
        margin=dict(t=10, b=10),
    )
    fig_t.add_vrect(
        x0="2023-09-12 00:00", x1="2023-09-12 20:00",
        fillcolor="#ef4444", opacity=0.2,
        annotation_text="📢 Pricing Announced", annotation_position="top left",
        annotation_font_color="#ef4444",
    )
    fig_t.add_vrect(
        x0="2023-09-22 00:00", x1="2023-09-22 23:59",
        fillcolor="#10b981", opacity=0.2,
        annotation_text="🚀 iPhone 15 Goes On Sale", annotation_position="top right",
        annotation_font_color="#10b981",
    )
    st.plotly_chart(fig_t, use_container_width=True)

    st.info("💡 Negative sentiment spikes on Sept 12 (pricing announcement) and recovers by Sept 22 (launch day) — driven by positive influencer reviews.")

with tab4:
    st.markdown("#### Filter & Explore Tweets")
    filter_sent = st.multiselect(
        "Filter by Sentiment", options=["Positive", "Negative", "Neutral"],
        default=["Positive", "Negative", "Neutral"]
    )
    filtered = df[df["sentiment"].isin(filter_sent)].copy()
    filtered["compound_score"] = filtered["compound_score"].round(3)
    display_cols = ["timestamp", "username", "tweet", "sentiment", "compound_score", "likes", "retweets", "location"]
    st.dataframe(
        filtered[display_cols].sort_values("compound_score", ascending=False).head(100),
        use_container_width=True,
        hide_index=True,
    )
    st.caption(f"Showing {min(100, len(filtered))} of {len(filtered):,} filtered tweets")
