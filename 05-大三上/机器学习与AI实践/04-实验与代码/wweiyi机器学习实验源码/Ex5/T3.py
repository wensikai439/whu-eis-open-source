import numpy as np
import pandas as pd
import networkx as nx
import community as community_louvain
import matplotlib.pyplot as plt
from matplotlib import cm
from collections import Counter
import math

def load_data():
    repost = pd.read_csv("repost.data.csv", sep='\t', engine='python', on_bad_lines='skip', encoding='utf-8')
    post = pd.read_csv("post.data.csv", sep='\t', engine='python', on_bad_lines='skip', encoding='utf-8')
    user = pd.read_csv("user.data.csv", sep='\t', engine='python', on_bad_lines='skip', encoding='utf-8')

    repost.columns = repost.columns.str.strip()
    user.columns = user.columns.str.strip()

    edges = repost[['rootuserid', 'userid']].dropna()
    node_attrs = user.set_index('userid').to_dict('index')

    G = nx.DiGraph()
    G.add_nodes_from(user['userid'])
    G.add_edges_from(edges.values)
    nx.set_node_attributes(G, node_attrs)

    G_undirected = G.to_undirected()

    partition = community_louvain.best_partition(G_undirected)
    mod = community_louvain.modularity(partition, G_undirected)
    print(f"模块度: {mod:.4f}")

    pos = nx.spring_layout(G_undirected, seed=42)
    colors = [partition.get(node, -1) for node in G_undirected.nodes()]

    plt.figure(figsize=(12,12))
    nx.draw_networkx_nodes(G_undirected, pos, node_size=50, cmap=cm.rainbow, node_color=colors)
    nx.draw_networkx_edges(G_undirected, pos, alpha=0.3)
    plt.title(f"Louvain Community Detection (模块度 = {mod:.4f})")
    plt.axis('off')
    plt.show()

    community_counts = {}
    for node, comm_id in partition.items():
        user_type = node_attrs.get(node, {}).get('userVip', None)
        if comm_id not in community_counts:
            community_counts[comm_id] = []
        community_counts[comm_id].append(user_type)

    for comm_id, types in community_counts.items():
        print(f"Community {comm_id}: {Counter(types)}")

if __name__ == "__main__":
    load_data()
