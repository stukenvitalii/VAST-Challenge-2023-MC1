import json
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from matplotlib.gridspec import GridSpec
import networkx as nx
from pathlib import Path

# Setup
plt.style.use('seaborn-v0_8-whitegrid')
sns.set_palette("Set2")
Path("visualizations").mkdir(exist_ok=True)

# Load data
with open('V1/MC1.json', encoding='utf-8') as f:
    data = json.load(f)

nodes = pd.DataFrame(data['nodes'])
links = pd.DataFrame(data['links'])

# Build NetworkX graph
G = nx.MultiDiGraph()
for _, node in nodes.iterrows():
    G.add_node(node['id'], type=node['type'], country=node.get('country', 'Unknown'))

for _, link in links.iterrows():
    G.add_edge(link['source'], link['target'], 
               weight=link['weight'], 
               link_type=link['type'])

# Load analysis results
analysis_df = pd.read_csv('entity_analysis.csv')
suspicious_entities = pd.read_csv('suspicious_entities.csv')

print("Creating visualizations...")

# ============================================================================
# VIZ 1: Degree Centrality Distribution (Top Entities)
# ============================================================================
fig, ax = plt.subplots(figsize=(12, 7))

top_by_degree = suspicious_entities.head(15).copy()
colors = ['#d62728' if t == 'vessel' else '#1f77b4' for t in top_by_degree['type']]

bars = ax.barh(range(len(top_by_degree)), top_by_degree['degree'], color=colors, edgecolor='black', linewidth=1.5)

ax.set_yticks(range(len(top_by_degree)))
ax.set_yticklabels(top_by_degree['id'], fontsize=10)
ax.set_xlabel('Degree Centrality (Number of Connections)', fontsize=12, fontweight='bold')
ax.set_title('Top 15 Most Connected Entities in Fishing Network\nRed: Vessels | Blue: Companies', 
             fontsize=14, fontweight='bold', pad=20)
ax.invert_yaxis()
ax.grid(axis='x', alpha=0.3)

for i, (idx, row) in enumerate(top_by_degree.iterrows()):
    ax.text(row['degree'] + 5, i, f"{row['degree']}", va='center', fontsize=9, fontweight='bold')

plt.tight_layout()
plt.savefig('visualizations/01_degree_centrality.png', dpi=300, bbox_inches='tight')
print("✓ Saved: 01_degree_centrality.png")
plt.close()

# ============================================================================
# VIZ 2: Risk Score Analysis
# ============================================================================
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))

# Risk score scatter
type_colors = {'vessel': '#d62728', 'company': '#1f77b4', 'person': '#2ca02c', 'organization': '#ff7f0e'}
scatter_data = suspicious_entities.head(20)
colors = [type_colors.get(t, '#999999') for t in scatter_data['type']]

ax1.scatter(scatter_data['degree'], scatter_data['risk_score'], 
           s=scatter_data['betweenness']*1000 + 50, 
           c=colors, alpha=0.6, edgecolors='black', linewidth=1.5)

for idx, row in scatter_data.iterrows():
    ax1.annotate(row['id'], (row['degree'], row['risk_score']), 
                fontsize=8, alpha=0.7, xytext=(5, 5), textcoords='offset points')

ax1.set_xlabel('Degree Centrality', fontsize=11, fontweight='bold')
ax1.set_ylabel('Risk Score', fontsize=11, fontweight='bold')
ax1.set_title('Entity Risk Assessment\n(Bubble size = Betweenness Centrality)', 
             fontsize=12, fontweight='bold')
ax1.grid(True, alpha=0.3)

# Risk score by type
type_risk = analysis_df[analysis_df['type'].isin(['vessel', 'company', 'person'])].groupby('type')['risk_score'].mean().sort_values()
ax2.barh(type_risk.index, type_risk.values, color=['#d62728', '#ff7f0e', '#1f77b4'])
ax2.set_xlabel('Average Risk Score', fontsize=11, fontweight='bold')
ax2.set_title('Average Risk by Entity Type', fontsize=12, fontweight='bold')
ax2.grid(axis='x', alpha=0.3)

for i, v in enumerate(type_risk.values):
    ax2.text(v + 0.01, i, f'{v:.3f}', va='center', fontweight='bold')

plt.tight_layout()
plt.savefig('visualizations/02_risk_analysis.png', dpi=300, bbox_inches='tight')
print("✓ Saved: 02_risk_analysis.png")
plt.close()

# ============================================================================
# VIZ 3: Relationship Type Network
# ============================================================================
fig, ax = plt.subplots(figsize=(12, 8))

# Create a subgraph of top suspicious entities
top_entities = suspicious_entities.head(10)['id'].values
subgraph_edges = links[
    (links['source'].isin(top_entities)) | (links['target'].isin(top_entities))
]

link_type_counts = subgraph_edges['type'].value_counts()
colors_links = {'membership': '#1f77b4', 'partnership': '#ff7f0e', 
               'family_relationship': '#2ca02c', 'ownership': '#d62728'}

wedges, texts, autotexts = ax.pie(link_type_counts.values, 
                                    labels=link_type_counts.index,
                                    autopct='%1.1f%%',
                                    colors=[colors_links.get(x, '#999999') for x in link_type_counts.index],
                                    startangle=90,
                                    textprops={'fontsize': 11, 'fontweight': 'bold'})

ax.set_title('Relationship Types in Suspicious Entity Networks\n(Top 10 entities)', 
            fontsize=13, fontweight='bold', pad=20)

# Add legend with counts
legend_labels = [f'{k}: {v}' for k, v in link_type_counts.items()]
ax.legend(legend_labels, loc='upper left', bbox_to_anchor=(1, 1), fontsize=10)

plt.tight_layout()
plt.savefig('visualizations/03_relationship_types.png', dpi=300, bbox_inches='tight')
print("✓ Saved: 03_relationship_types.png")
plt.close()

# ============================================================================
# VIZ 4: Ownership Chain Complexity
# ============================================================================
fig, ax = plt.subplots(figsize=(13, 8))

ownership_links = links[links['type'] == 'ownership']
entity_ownership = ownership_links['source'].value_counts().head(12)

# Get entity types
ownership_data = []
for entity_id, count in entity_ownership.items():
    entity_info = nodes[nodes['id'] == entity_id]
    if len(entity_info) > 0:
        ownership_data.append({
            'entity': entity_id,
            'count': count,
            'type': entity_info.iloc[0]['type']
        })

ownership_df = pd.DataFrame(ownership_data).sort_values('count', ascending=True)
ownership_df = ownership_df.reset_index(drop=True)
type_colors_map = {'vessel': '#d62728', 'company': '#1f77b4', 'person': '#2ca02c', 'organization': '#ff7f0e'}
colors_bar = [type_colors_map.get(t, '#999999') for t in ownership_df['type']]

ax.barh(range(len(ownership_df)), ownership_df['count'], color=colors_bar, edgecolor='black', linewidth=1.5)
ax.set_yticks(range(len(ownership_df)))
ax.set_yticklabels(ownership_df['entity'], fontsize=9)
ax.set_xlabel('Number of Owned Entities', fontsize=12, fontweight='bold')
ax.set_title('Complex Ownership Chains: Top Entities Owning Others\nIndicator of Shell Company Networks', 
            fontsize=13, fontweight='bold', pad=20)
ax.grid(axis='x', alpha=0.3)

for i, (idx, row) in enumerate(ownership_df.iterrows()):
    ax.text(row['count'] + 0.5, i, f"{int(row['count'])}", va='center', fontweight='bold')

plt.tight_layout()
plt.savefig('visualizations/04_ownership_chains.png', dpi=300, bbox_inches='tight')
print("✓ Saved: 04_ownership_chains.png")
plt.close()

# ============================================================================
# VIZ 5: Network Centrality Metrics Heatmap
# ============================================================================
fig, ax = plt.subplots(figsize=(12, 10))

# Prepare data for heatmap
heatmap_data = suspicious_entities.head(15)[['id', 'degree_centrality', 'betweenness', 'closeness', 'pagerank']].copy()
heatmap_data.set_index('id', inplace=True)

# Normalize for visualization
from sklearn.preprocessing import MinMaxScaler
scaler = MinMaxScaler()
heatmap_normalized = pd.DataFrame(
    scaler.fit_transform(heatmap_data),
    index=heatmap_data.index,
    columns=heatmap_data.columns
)

sns.heatmap(heatmap_normalized, annot=True, fmt='.2f', cmap='YlOrRd', 
           cbar_kws={'label': 'Normalized Score'}, ax=ax, linewidths=0.5, linecolor='gray')

ax.set_title('Network Centrality Metrics for Top 15 Suspicious Entities\n(Darker = Higher Risk)', 
            fontsize=13, fontweight='bold', pad=20)
ax.set_xlabel('Centrality Metrics', fontsize=11, fontweight='bold')
ax.set_ylabel('Entity ID', fontsize=11, fontweight='bold')
plt.setp(ax.get_yticklabels(), rotation=0, fontsize=9)
plt.setp(ax.get_xticklabels(), rotation=45, ha='right', fontsize=10)

plt.tight_layout()
plt.savefig('visualizations/05_centrality_heatmap.png', dpi=300, bbox_inches='tight')
print("✓ Saved: 05_centrality_heatmap.png")
plt.close()

# ============================================================================
# VIZ 6: Entity Type Distribution in Suspicious Network
# ============================================================================
fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(14, 10))

# All entities type distribution
type_counts = analysis_df['type'].value_counts().head(8)
ax1.bar(range(len(type_counts)), type_counts.values, color='steelblue', edgecolor='black', linewidth=1.5)
ax1.set_xticks(range(len(type_counts)))
ax1.set_xticklabels(type_counts.index, rotation=45, ha='right')
ax1.set_ylabel('Count', fontsize=10, fontweight='bold')
ax1.set_title('Overall Entity Type Distribution', fontsize=11, fontweight='bold')
ax1.grid(axis='y', alpha=0.3)

# Suspicious entities type distribution
susp_types = suspicious_entities['type'].value_counts()
colors_pie = ['#d62728' if t == 'vessel' else '#1f77b4' if t == 'company' else '#ff7f0e' for t in susp_types.index]
ax2.pie(susp_types.values, labels=susp_types.index, autopct='%1.1f%%', colors=colors_pie, startangle=90)
ax2.set_title('Suspicious Entities Type Distribution\n(High Degree + High Risk)', fontsize=11, fontweight='bold')

# Risk score distribution
ax3.hist(analysis_df['risk_score'], bins=30, color='coral', edgecolor='black', alpha=0.7)
ax3.axvline(analysis_df['risk_score'].mean(), color='red', linestyle='--', linewidth=2, label='Mean')
ax3.set_xlabel('Risk Score', fontsize=10, fontweight='bold')
ax3.set_ylabel('Frequency', fontsize=10, fontweight='bold')
ax3.set_title('Risk Score Distribution (All Entities)', fontsize=11, fontweight='bold')
ax3.legend()
ax3.grid(axis='y', alpha=0.3)

# Country distribution of top suspects
top_suspects_countries = suspicious_entities.head(15)['country'].value_counts()
ax4.barh(range(len(top_suspects_countries)), top_suspects_countries.values, color='teal', edgecolor='black', linewidth=1.5)
ax4.set_yticks(range(len(top_suspects_countries)))
ax4.set_yticklabels(top_suspects_countries.index, fontsize=9)
ax4.set_xlabel('Number of Entities', fontsize=10, fontweight='bold')
ax4.set_title('Geographic Distribution of Top Suspicious Entities', fontsize=11, fontweight='bold')
ax4.grid(axis='x', alpha=0.3)

plt.tight_layout()
plt.savefig('visualizations/06_comprehensive_analysis.png', dpi=300, bbox_inches='tight')
print("✓ Saved: 06_comprehensive_analysis.png")
plt.close()

print("\n" + "="*80)
print("All visualizations created successfully!")
print("="*80)

