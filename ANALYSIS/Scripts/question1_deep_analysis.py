import json
import pandas as pd

# Load the data
with open('V1/MC1.json', encoding='utf-8') as f:
    data = json.load(f)

nodes = data['nodes']
links = data['links']

# Convert to DataFrames for analysis
nodes_df = pd.DataFrame(nodes)
links_df = pd.DataFrame(links)

print("=" * 80)
print("NODES ANALYSIS")
print("=" * 80)
print(f"Total nodes: {len(nodes_df)}")
print(f"\nColumns: {list(nodes_df.columns)}")
print(f"\nNode types:\n{nodes_df['type'].value_counts()}")
print(f"\nCountries represented: {nodes_df['country'].nunique()}")
print(f"Top countries:\n{nodes_df['country'].value_counts().head(10)}")

print("\n" + "=" * 80)
print("LINKS ANALYSIS")
print("=" * 80)
print(f"Total links: {len(links_df)}")
print(f"\nColumns: {list(links_df.columns)}")
if 'type' in links_df.columns:
    print(f"\nLink types:\n{links_df['type'].value_counts()}")
print(f"\nWeight statistics:\n{links_df['weight'].describe()}")

print("\n" + "=" * 80)
print("SAMPLE DATA")
print("=" * 80)
print("\nSample nodes:")
print(nodes_df.head(10))
print("\nSample links:")
print(links_df.head(10))

# Find nodes with most connections
node_degrees = {}
for node in nodes_df['id']:
    degree = len(links_df[(links_df['source'] == node) | (links_df['target'] == node)])
    if degree > 0:
        node_degrees[node] = degree

sorted_nodes = sorted(node_degrees.items(), key=lambda x: x[1], reverse=True)
print("\n" + "=" * 80)
print("TOP 20 MOST CONNECTED ENTITIES")
print("=" * 80)
for node, degree in sorted_nodes[:20]:
    node_info = nodes_df[nodes_df['id'] == node].iloc[0]
    print(f"{node}: {degree} connections (Type: {node_info.get('type', 'N/A')}, Country: {node_info.get('country', 'N/A')})")

