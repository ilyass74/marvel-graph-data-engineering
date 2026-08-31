import streamlit as st
import pandas as pd
from neo4j import GraphDatabase
import plotly.graph_objects as go
import networkx as nx

st.set_page_config(page_title="Marvel Graph", layout="wide")
st.title("🕸️ Multivers Marvel – Réseau des Personnages")

URI = "bolt://localhost:7687"
AUTH = ("neo4j", "password123")

@st.cache_data
def load_graph():
    with GraphDatabase.driver(URI, auth=AUTH) as driver:
        with driver.session() as session:
            result = session.run(
                "MATCH (a:Character)-[r:INTERACTS_WITH]->(b:Character) "
                "RETURN a.name AS source, b.name AS target, r.weight AS weight"
            )
            records = [record.data() for record in result]
    return pd.DataFrame(records)

df = load_graph()

if df.empty:
    st.warning("Aucune interaction trouvée dans Neo4j.")
else:
    st.subheader("📊 Statistiques")
    col1, col2, col3 = st.columns(3)
    col1.metric("Nombre de relations", len(df))
    col2.metric("Personnages uniques", len(set(df["source"]).union(set(df["target"]))))
    col3.metric("Poids total des interactions", df["weight"].sum())

    st.divider()
    st.subheader("🔗 Visualisation du réseau")

    G = nx.Graph()
    for _, row in df.iterrows():
        G.add_edge(row["source"], row["target"], weight=row["weight"])

    pos = nx.spring_layout(G, seed=42)

    edge_x = []
    edge_y = []
    for edge in G.edges():
        x0, y0 = pos[edge[0]]
        x1, y1 = pos[edge[1]]
        edge_x.extend([x0, x1, None])
        edge_y.extend([y0, y1, None])

    edge_trace = go.Scatter(
        x=edge_x, y=edge_y,
        line=dict(width=1, color='#888'),
        hoverinfo='none',
        mode='lines'
    )

    node_x = []
    node_y = []
    node_text = []
    for node in G.nodes():
        x, y = pos[node]
        node_x.append(x)
        node_y.append(y)
        node_text.append(node)

    node_trace = go.Scatter(
        x=node_x, y=node_y,
        mode='markers+text',
        text=node_text,
        textposition="top center",
        hoverinfo='text',
        marker=dict(
            size=20,
            color='lightblue',
            line=dict(color='darkblue', width=2)
        )
    )

    fig = go.Figure(data=[edge_trace, node_trace],
                    layout=go.Layout(
                        title=dict(text="Réseau des interactions Marvel", font=dict(size=16)),
                        showlegend=False,
                        hovermode='closest',
                        margin=dict(b=20,l=5,r=5,t=40),
                        annotations=[ dict(
                            showarrow=False,
                            xref="paper", yref="paper",
                            x=0.005, y=-0.002
                        )],
                        xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
                        yaxis=dict(showgrid=False, zeroline=False, showticklabels=False))
                    )
    st.plotly_chart(fig, use_container_width=True)

    st.divider()
    st.subheader("📋 Détail des relations")
    st.dataframe(df, use_container_width=True)

    csv = df.to_csv(index=False).encode('utf-8')
    st.download_button("⬇️ Télécharger les relations en CSV", csv, "marvel_interactions.csv", "text/csv")
