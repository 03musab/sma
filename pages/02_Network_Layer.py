"""
Layer 2: Network Layer — Influencer Analysis
Seven Layer Social Media Analytics Framework
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import networkx as nx
from pyvis.network import Network
import tempfile, os, sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from utils.data_loader import load_data
from utils.network import build_influence_graph, centrality_table

st.set_page_config(page_title="Layer 2: Network Analysis", page_icon="🕸️", layout="wide")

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
.stTabs [aria-selected="true"]{background:linear-gradient(135deg,#8b5cf6,#6366f1) !important;color:white !important;}
p, span, div, li, td, th, label { color: #ffffff !important; }
</style>
""", unsafe_allow_html=True)

df = load_data()

st.markdown("""
<div style='background:#1a1a1a;border:2px solid #333333;border-radius:16px;padding:28px 36px;margin-bottom:24px;'>
    <div style='font-size:0.75rem;color:#888888;font-weight:700;letter-spacing:3px;text-transform:uppercase;'>Layer 2 · Seven Layer Framework</div>
    <h1 style='font-size:1.9rem;font-weight:800;margin:8px 0 6px;'>🕸️ Network Layer — Influencer Analysis</h1>
    <p style='color:#aaaaaa;font-size:0.9rem;margin:0;'>
        Mapping the influence network around the iPhone 15 launch using NetworkX.
        Betweenness centrality identifies the most pivotal voices in the conversation.
    </p>
</div>
""", unsafe_allow_html=True)

G = build_influence_graph(df)
ct = centrality_table(G)

c1, c2, c3, c4 = st.columns(4)
with c1:
    st.metric("👥 Network Nodes", len(G.nodes))
with c2:
    st.metric("🔗 Connections", len(G.edges))
with c3:
    top_user = ct.iloc[0]["Username"]
    st.metric("⭐ Top Influencer", f"@{top_user}")
with c4:
    avg_followers = int(df["followers"].mean())
    st.metric("📊 Avg Followers", f"{avg_followers:,}")

st.markdown("---")

tab1, tab2, tab3 = st.tabs(["🕸️ Network Graph", "📊 Centrality Rankings", "📈 Follower Distribution"])

with tab1:
    st.markdown("#### Interactive Influencer Network")
    st.markdown(
        "<p style='color:#888888;font-size:0.85rem;'>Node size = follower count. Edge = mention/retweet relationship. "
        "Purple = mega influencer · Blue = regular user</p>",
        unsafe_allow_html=True
    )

    net = Network(height="550px", width="100%", bgcolor="#0a0a0a", font_color="#ffffff", directed=True)
    net.barnes_hut(gravity=-8000, central_gravity=0.3, spring_length=150)

    top_5_nodes = ct.head(5)["Username"].tolist()
    for node, data in G.nodes(data=True):
        followers = data.get("followers", 1000)
        size = max(10, min(50, followers // 400_000 + 10))
        if node in top_5_nodes:
            color = "#8b5cf6"
            size = max(size, 30)
            label = f"@{node}"
        else:
            color = "#3b82f6"
            label = f"@{node[:10]}"
        net.add_node(node, label=label, size=size, color=color,
                     title=f"@{node}\nFollowers: {followers:,}")

    for src, dst, data in G.edges(data=True):
        net.add_edge(src, dst, color="#444444", width=data.get("weight", 1) * 0.8)

    with tempfile.NamedTemporaryFile(delete=False, suffix=".html", mode="w") as f:
        net.save_graph(f.name)
        html_path = f.name

    with open(html_path, "r", encoding="utf-8") as f:
        raw_html = f.read()
    os.unlink(html_path)

    st.components.v1.html(raw_html, height=560, scrolling=False)

    st.markdown("""
    <div style='background:#1a1a1a;border-left:4px solid #8b5cf6;
        border-radius:0 8px 8px 0;padding:12px 16px;margin-top:10px;'>
        <b style='color:#8b5cf6;'>Interpretation:</b>
        <span style='color:#aaaaaa;font-size:0.85rem;'> Purple nodes are mega-influencers
        (e.g. MKBHD, UnboxTherapy). Their high betweenness centrality means
        information flows <em>through</em> them — removing them would fragment the conversation network.</span>
    </div>
    """, unsafe_allow_html=True)

with tab2:
    st.markdown("#### Centrality Ranking Table")
    c_left, c_right = st.columns([1.2, 1])

    with c_left:
        display_ct = ct.head(20).copy()
        display_ct["Followers"] = display_ct["Followers"].apply(lambda x: f"{x:,}")
        display_ct.index = display_ct.index + 1
        display_ct.index.name = "Rank"
        st.dataframe(display_ct, use_container_width=True)

    with c_right:
        st.markdown("#### Top 10 by Betweenness Centrality")
        top10 = ct.head(10)
        fig_bc = px.bar(
            top10, x="Betweenness Centrality", y="Username",
            orientation="h",
            color="Betweenness Centrality",
            color_continuous_scale=["#1a1a1a", "#6366f1", "#a78bfa"],
            text="Betweenness Centrality",
        )
        fig_bc.update_layout(
            paper_bgcolor="#0a0a0a", plot_bgcolor="#0a0a0a",
            font_color="#ffffff", showlegend=False,
            xaxis=dict(gridcolor="#333333", color="#ffffff"),
            yaxis=dict(gridcolor="#333333", color="#ffffff", autorange="reversed"),
            coloraxis_showscale=False,
            margin=dict(t=10, b=10),
        )
        fig_bc.update_traces(texttemplate="%{text:.4f}", textposition="outside", textfont_color="#ffffff")
        st.plotly_chart(fig_bc, use_container_width=True)

    st.markdown("""
    > **Betweenness Centrality** measures how often a node lies on the shortest path between other nodes.
    > A high score means the influencer acts as a **bridge** in the information network.
    """)

with tab3:
    st.markdown("#### Follower Count Distribution (Log Scale)")
    fig_hist = px.histogram(
        df, x="followers", log_x=True, nbins=60,
        color_discrete_sequence=["#8b5cf6"],
        labels={"followers": "Follower Count (log scale)"},
    )
    fig_hist.update_layout(
        paper_bgcolor="#0a0a0a", plot_bgcolor="#0a0a0a",
        font_color="#ffffff",
        xaxis=dict(gridcolor="#333333", color="#ffffff"),
        yaxis=dict(gridcolor="#333333", color="#ffffff", title="Number of Users"),
        margin=dict(t=10, b=10),
    )
    st.plotly_chart(fig_hist, use_container_width=True)

    st.markdown("#### Top 5 Mega-Influencers")
    top5 = df.nlargest(5, "followers")[["username", "followers", "engagement", "sentiment", "tweet"]].copy()
    top5["followers"] = top5["followers"].apply(lambda x: f"{x:,}")
    top5.columns = ["Username", "Followers", "Engagement", "Sentiment", "Sample Tweet"]
    st.dataframe(top5, use_container_width=True, hide_index=True)
