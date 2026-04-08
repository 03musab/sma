"""Network graph utilities for influencer analysis."""

import networkx as nx
import pandas as pd
import random


def build_influence_graph(df: pd.DataFrame) -> nx.DiGraph:
    """
    Build a directed graph where edges represent influence/mention relationships.
    Top influencers (high followers) are hub nodes.
    """
    random.seed(42)
    G = nx.DiGraph()

    # Sort by followers descending
    top = df.nlargest(50, "followers")[["username", "followers", "engagement"]].drop_duplicates("username")

    for _, row in top.iterrows():
        G.add_node(
            row["username"],
            followers=int(row["followers"]),
            engagement=int(row["engagement"]),
            size=max(5, min(60, int(row["followers"] / 500_000) + 5)),
        )

    # Add edges: smaller nodes mention larger hub nodes
    nodes = list(top["username"])
    top_5 = top.nlargest(5, "followers")["username"].tolist()

    for node in nodes:
        if node not in top_5:
            hub = random.choice(top_5)
            G.add_edge(node, hub, weight=random.randint(1, 5))
            if random.random() > 0.6:
                peer = random.choice(nodes)
                if peer != node:
                    G.add_edge(node, peer, weight=1)

    return G


def centrality_table(G: nx.DiGraph) -> pd.DataFrame:
    """Return a sorted DataFrame of betweenness centrality scores."""
    bc = nx.betweenness_centrality(G)
    ic = nx.in_degree_centrality(G)
    rows = []
    for node, score in bc.items():
        rows.append({
            "Username": node,
            "Betweenness Centrality": round(score, 4),
            "In-Degree Centrality": round(ic.get(node, 0), 4),
            "Followers": G.nodes[node].get("followers", 0),
        })
    df = pd.DataFrame(rows).sort_values("Betweenness Centrality", ascending=False)
    return df.reset_index(drop=True)
