import json
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from collections import defaultdict, Counter
import networkx as nx
from pathlib import Path

# Setup
plt.style.use('seaborn-v0_8-darkgrid')
sns.set_palette("husl")
Path("visualizations").mkdir(exist_ok=True)

# Load data
print("Loading data...")
with open('V1/MC1.json', encoding='utf-8') as f:
    data = json.load(f)

nodes = pd.DataFrame(data['nodes'])
links = pd.DataFrame(data['links'])

print(f"Loaded {len(nodes)} nodes and {len(links)} links")

# Build NetworkX graph
G = nx.MultiDiGraph()
for _, node in nodes.iterrows():
    G.add_node(node['id'], type=node['type'], country=node.get('country', 'Unknown'))

for _, link in links.iterrows():
    G.add_edge(link['source'], link['target'], 
               weight=link['weight'], 
               link_type=link['type'])

print(f"Network graph created: {len(G.nodes())} nodes, {len(G.edges())} edges")

# Calculate network metrics
print("\nCalculating network metrics...")
degree_centrality = nx.degree_centrality(G)
betweenness = nx.betweenness_centrality(G, weight='weight')
closeness = nx.closeness_centrality(G)
pagerank = nx.pagerank(G, weight='weight')

# Create comprehensive analysis DataFrame
analysis_data = []
for node_id in G.nodes():
    node_info = nodes[nodes['id'] == node_id]
    if len(node_info) > 0:
        node_info = node_info.iloc[0]
        analysis_data.append({
            'id': node_id,
            'type': node_info['type'],
            'country': node_info.get('country', 'Unknown'),
            'degree': G.degree(node_id),
            'degree_centrality': degree_centrality.get(node_id, 0),
            'betweenness': betweenness.get(node_id, 0),
            'closeness': closeness.get(node_id, 0),
            'pagerank': pagerank.get(node_id, 0),
        })

analysis_df = pd.DataFrame(analysis_data)

# Calculate combined risk score (normalized and weighted)
max_degree = analysis_df['degree'].max()
max_betweenness = analysis_df['betweenness'].max()
max_pagerank = analysis_df['pagerank'].max()

analysis_df['risk_score'] = (
    (analysis_df['degree'] / max_degree) * 0.4 +
    (analysis_df['betweenness'] / max_betweenness) * 0.3 +
    (analysis_df['pagerank'] / max_pagerank) * 0.3
)

# Identify suspicious patterns
print("\nIdentifying suspicious patterns...")

# High-degree vessels and companies (indicators of IUU fishing networks)
suspicious_types = ['vessel', 'company']
suspicious_entities = analysis_df[
    (analysis_df['type'].isin(suspicious_types)) & 
    (analysis_df['degree'] > analysis_df['degree'].quantile(0.75))
].sort_values('risk_score', ascending=False)

print("\n" + "=" * 80)
print("TOP SUSPICIOUS ENTITIES FOR ILLEGAL FISHING")
print("=" * 80)
print(suspicious_entities[['id', 'type', 'country', 'degree', 'risk_score']].head(20).to_string())

# Analyze relationship types
print("\n" + "=" * 80)
print("RELATIONSHIP TYPE DISTRIBUTION")
print("=" * 80)
print(links['type'].value_counts())

# Find complex ownership chains
print("\n" + "=" * 80)
print("ENTITIES WITH COMPLEX OWNERSHIP CHAINS")
print("=" * 80)
ownership_links = links[links['type'] == 'ownership']
owners = ownership_links['source'].value_counts()
owners_info = []
for owner_id, count in owners.head(15).items():
    owner_node = nodes[nodes['id'] == owner_id]
    if len(owner_node) > 0:
        owners_info.append({
            'Entity': owner_id,
            'Type': owner_node.iloc[0]['type'],
            'Owns': count,
            'Country': owner_node.iloc[0].get('country', 'Unknown')
        })
print(pd.DataFrame(owners_info).to_string())

# Save analysis results
analysis_df.to_csv('entity_analysis.csv', index=False)
suspicious_entities.to_csv('suspicious_entities.csv', index=False)

print("\n" + "=" * 80)
print("Analysis saved to CSV files")
print("=" * 80)

# Export for visualization
with open('analysis_summary.json', 'w') as f:
    json.dump({
        'total_nodes': len(G.nodes()),
        'total_edges': len(G.edges()),
        'top_entities': suspicious_entities[['id', 'type', 'degree', 'risk_score']].head(10).to_dict('records'),
        'link_types': links['type'].value_counts().to_dict(),
    }, f, indent=2)

print("Summary saved to analysis_summary.json")

