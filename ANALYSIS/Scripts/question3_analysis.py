"""
Question 3 Analysis: Discovery of Investigation Candidates
Shows how visual analytics identifies entities worthy of further investigation
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from matplotlib.patches import Rectangle, FancyBboxPatch
import warnings
warnings.filterwarnings('ignore')

# Set style
plt.style.use('seaborn-v0_8-darkgrid')
sns.set_palette("husl")

# Load data
df = pd.read_csv('entity_analysis.csv')

# Known suspects (exclude from investigation candidate list)
known_suspects = [
    'png xi  line',
    'mar del oeste pic',
    'faroe islands shrimp shark',
    'spanish shrimp  carriers',
    'playa del cielo kga'
]

# Create normalized name column for comparison
df['name_lower'] = df['id'].str.strip().str.lower()

# Filter out known suspects
investigation_candidates = df[~df['name_lower'].isin(known_suspects)].copy()

print(f"Total entities: {len(df)}")
print(f"Known suspects: {len(known_suspects)}")
print(f"Investigation candidates: {len(investigation_candidates)}")

# ===== FIGURE 1: Discovery Methodology (4-panel) =====
fig, axes = plt.subplots(2, 2, figsize=(16, 12))
fig.suptitle('Question 3: Visual Analytics Discovery Methodology\nHow to Identify Investigation Candidates', 
             fontsize=16, fontweight='bold', y=0.995)

# ===== Panel 1: Risk Score Distribution with Threshold =====
ax1 = axes[0, 0]

# Get top candidates by risk score (excluding known suspects)
top_candidates = investigation_candidates.nlargest(50, 'risk_score')

# Plot distribution
ax1.hist(investigation_candidates['risk_score'], bins=50, alpha=0.7, color='#1f77b4', edgecolor='black')

# Mark suspect threshold
suspect_avg = df[df['name_lower'].isin(known_suspects)]['risk_score'].mean()
ax1.axvline(suspect_avg, color='red', linestyle='--', linewidth=3, label=f'Known Suspect Avg ({suspect_avg:.2f})')
ax1.axvline(0.3, color='orange', linestyle='--', linewidth=2, label='Investigation Threshold (0.30)')

ax1.set_xlabel('Risk Score', fontsize=11, fontweight='bold')
ax1.set_ylabel('Number of Entities', fontsize=11, fontweight='bold')
ax1.set_title('1. Risk Score Distribution\n(Red line = Known suspect average)', fontsize=12, fontweight='bold')
ax1.legend(fontsize=10)
ax1.grid(True, alpha=0.3)

# ===== Panel 2: Centrality vs Risk (with candidate highlighting) =====
ax2 = axes[0, 1]

# Get top candidates by different metrics
top_risk = investigation_candidates.nlargest(30, 'risk_score')
top_centrality = investigation_candidates.nlargest(30, 'degree')

# Merge and get unique candidates
candidate_set = pd.concat([top_risk, top_centrality]).drop_duplicates(subset=['id'])

# Plot all entities (small)
ax2.scatter(investigation_candidates['degree'], investigation_candidates['risk_score'],
           alpha=0.3, s=30, color='lightblue', label='Other entities', edgecolors='none')

# Plot known suspects
known_data = df[df['name_lower'].isin(known_suspects)]
ax2.scatter(known_data['degree'], known_data['risk_score'],
           alpha=0.8, s=200, color='red', marker='*', edgecolors='darkred', linewidth=2,
           label='Known Suspects')

# Plot candidates
ax2.scatter(candidate_set['degree'], candidate_set['risk_score'],
           alpha=0.7, s=150, color='orange', edgecolors='darkorange', linewidth=1.5,
           label='Investigation Candidates')

# Add annotations for top candidates
for idx, row in candidate_set.nlargest(5, 'risk_score').iterrows():
    ax2.annotate(row['id'][:15], (row['degree'], row['risk_score']),
                fontsize=8, alpha=0.7, xytext=(5,5), textcoords='offset points')

ax2.set_xlabel('Degree Centrality (Connections)', fontsize=11, fontweight='bold')
ax2.set_ylabel('Risk Score', fontsize=11, fontweight='bold')
ax2.set_title('2. Risk vs Centrality\n(Orange = Investigation candidates)', fontsize=12, fontweight='bold')
ax2.legend(fontsize=9, loc='upper left')
ax2.grid(True, alpha=0.3)

# ===== Panel 3: Discovery Method Effectiveness =====
ax3 = axes[1, 0]

# Calculate different scoring methods
investigation_candidates['combined_score'] = (
    investigation_candidates['degree_centrality'] * 0.3 +
    investigation_candidates['betweenness'] * 0.4 +
    investigation_candidates['risk_score'] * 0.3
)

# Get top 20 candidates by combined score
discovery_methods = pd.DataFrame({
    'By Risk Score Only': investigation_candidates.nlargest(20, 'risk_score')['id'].values[:5],
    'By Centrality': investigation_candidates.nlargest(20, 'degree')['id'].values[:5],
    'By Betweenness': investigation_candidates.nlargest(20, 'betweenness')['id'].values[:5],
    'By Combined Score': investigation_candidates.nlargest(20, 'combined_score')['id'].values[:5]
})

# Calculate overlap
methods = ['Risk Only', 'Centrality', 'Betweenness', 'Combined']
overlap_scores = [
    investigation_candidates.nlargest(20, 'risk_score')['risk_score'].mean(),
    investigation_candidates.nlargest(20, 'degree')['risk_score'].mean(),
    investigation_candidates.nlargest(20, 'betweenness')['risk_score'].mean(),
    investigation_candidates.nlargest(20, 'combined_score')['risk_score'].mean()
]

bars = ax3.bar(methods, overlap_scores, color=['#ff7f0e', '#2ca02c', '#d62728', '#9467bd'],
              alpha=0.7, edgecolor='black', linewidth=2)

ax3.set_ylabel('Average Risk Score of Top 20', fontsize=11, fontweight='bold')
ax3.set_title('3. Discovery Method Effectiveness\n(Higher = Better candidate identification)', fontsize=12, fontweight='bold')
ax3.set_ylim(0, max(overlap_scores) * 1.2)
ax3.grid(True, axis='y', alpha=0.3)

# Add value labels
for bar, score in zip(bars, overlap_scores):
    height = bar.get_height()
    ax3.text(bar.get_x() + bar.get_width()/2., height,
            f'{score:.3f}', ha='center', va='bottom', fontweight='bold', fontsize=10)

# ===== Panel 4: Investigation Priority Matrix =====
ax4 = axes[1, 1]

# Create priority tiers
priority_data = investigation_candidates.copy()
priority_data['tier'] = 'Low'
priority_data.loc[priority_data['risk_score'] >= 0.3, 'tier'] = 'Medium'
priority_data.loc[priority_data['risk_score'] >= 0.5, 'tier'] = 'High'
priority_data.loc[priority_data['combined_score'] >= np.percentile(priority_data['combined_score'], 90), 'tier'] = 'Critical'

# Color map for tiers
tier_colors = {'Low': '#90ee90', 'Medium': '#ffd700', 'High': '#ff9999', 'Critical': '#ff0000'}
tier_order = ['Low', 'Medium', 'High', 'Critical']

# Plot by tier
for tier in tier_order:
    tier_data = priority_data[priority_data['tier'] == tier]
    ax4.scatter(tier_data['degree'], tier_data['betweenness'],
               s=tier_data['risk_score']*1000 + 50, color=tier_colors[tier],
               alpha=0.6, edgecolors='black', linewidth=1, label=tier)

ax4.set_xlabel('Degree Centrality', fontsize=11, fontweight='bold')
ax4.set_ylabel('Betweenness Centrality', fontsize=11, fontweight='bold')
ax4.set_title('4. Investigation Priority Tiers\n(Size = Risk score, Color = Priority tier)', fontsize=12, fontweight='bold')
ax4.legend(fontsize=10, loc='upper right')
ax4.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig('visualizations/Q3_01_discovery_methodology.png', dpi=300, bbox_inches='tight')
print("\n✓ Saved: Q3_01_discovery_methodology.png")
plt.close()

# ===== FIGURE 2: Top Investigation Candidates (3-panel) =====
fig, axes = plt.subplots(1, 3, figsize=(18, 6))
fig.suptitle('Question 3 (Continued): Top Investigation Candidates Identified', 
             fontsize=14, fontweight='bold', y=0.98)

# ===== Panel 5: Top 15 Candidates by Risk Score =====
ax1 = axes[0]

top_15_risk = investigation_candidates.nlargest(15, 'risk_score')
y_pos = np.arange(len(top_15_risk))

bars = ax1.barh(y_pos, top_15_risk['risk_score'].values,
               color=['#d62728' if x > 0.5 else '#ff9999' for x in top_15_risk['risk_score'].values],
               alpha=0.75, edgecolor='black', linewidth=1.5)

ax1.set_yticks(y_pos)
ax1.set_yticklabels([name[:20] for name in top_15_risk['id'].values], fontsize=9)
ax1.set_xlabel('Risk Score', fontsize=11, fontweight='bold')
ax1.set_title('5. Top 15 by Risk Score\n(Highest suspicious activity)', fontsize=12, fontweight='bold')
ax1.grid(True, axis='x', alpha=0.3)

# Add value labels
for i, (bar, val) in enumerate(zip(bars, top_15_risk['risk_score'].values)):
    ax1.text(val + 0.01, i, f'{val:.3f}', va='center', fontsize=9, fontweight='bold')

# ===== Panel 6: Top 15 Candidates by Combined Network Metrics =====
ax2 = axes[1]

# Calculate combined network importance
investigation_candidates['network_importance'] = (
    investigation_candidates['degree_centrality'] * 0.35 +
    investigation_candidates['betweenness'] * 0.35 +
    investigation_candidates['pagerank'] * 0.30
)

top_15_network = investigation_candidates.nlargest(15, 'network_importance')
y_pos = np.arange(len(top_15_network))

bars = ax2.barh(y_pos, top_15_network['network_importance'].values,
               color=['#2ca02c' if x > investigation_candidates['network_importance'].quantile(0.75) else '#90ee90' 
                      for x in top_15_network['network_importance'].values],
               alpha=0.75, edgecolor='black', linewidth=1.5)

ax2.set_yticks(y_pos)
ax2.set_yticklabels([name[:20] for name in top_15_network['id'].values], fontsize=9)
ax2.set_xlabel('Network Importance Score', fontsize=11, fontweight='bold')
ax2.set_title('6. Top 15 by Network Position\n(Central coordination nodes)', fontsize=12, fontweight='bold')
ax2.grid(True, axis='x', alpha=0.3)

# Add value labels
for i, (bar, val) in enumerate(zip(bars, top_15_network['network_importance'].values)):
    ax2.text(val + 0.0002, i, f'{val:.4f}', va='center', fontsize=8, fontweight='bold')

# ===== Panel 7: Comparison - Known Suspects vs Candidates =====
ax3 = axes[2]

# Calculate statistics
known_risk = df[df['name_lower'].isin(known_suspects)]['risk_score'].values
candidate_risk = investigation_candidates.nlargest(50, 'risk_score')['risk_score'].values

categories = ['Known Suspects', 'Top 50 Candidates', 'All Others']
avg_risk = [
    known_risk.mean(),
    candidate_risk.mean(),
    investigation_candidates.iloc[50:]['risk_score'].mean()
]

colors_comp = ['#d62728', '#ff9999', '#90ee90']
bars = ax3.bar(categories, avg_risk, color=colors_comp, alpha=0.75, edgecolor='black', linewidth=2)

ax3.set_ylabel('Average Risk Score', fontsize=11, fontweight='bold')
ax3.set_title('7. Risk Profile Comparison\n(Candidates vs Known Suspects)', fontsize=12, fontweight='bold')
ax3.set_ylim(0, max(avg_risk) * 1.3)
ax3.grid(True, axis='y', alpha=0.3)

# Add value labels and counts
known_data = df[df['name_lower'].isin(known_suspects)]
labels = [f'Suspects\n(n={len(known_data)})', f'Top 50\n(n={len(candidate_risk)})', f'Others\n(n={len(investigation_candidates)-50})']
for i, (bar, avg, label) in enumerate(zip(bars, avg_risk, labels)):
    height = bar.get_height()
    ax3.text(bar.get_x() + bar.get_width()/2., height + 0.01,
            f'{avg:.3f}', ha='center', va='bottom', fontweight='bold', fontsize=10)
    ax3.text(bar.get_x() + bar.get_width()/2., -0.02,
            label, ha='center', va='top', fontsize=9, style='italic')

plt.tight_layout()
plt.savefig('visualizations/Q3_02_candidates_ranking.png', dpi=300, bbox_inches='tight')
print("✓ Saved: Q3_02_candidates_ranking.png")
plt.close()

# Export top candidates for the response
print("\n" + "="*70)
print("TOP INVESTIGATION CANDIDATES")
print("="*70)

top_20 = investigation_candidates.nlargest(20, 'combined_score')[['id', 'type', 'degree', 'risk_score', 'betweenness']]
print("\nTop 20 by Combined Risk Score:")
print(top_20.to_string())

# Export for text response
top_candidates_export = investigation_candidates.nlargest(10, 'risk_score')[
    ['id', 'type', 'degree', 'betweenness', 'risk_score']
]

print("\n" + "="*70)
print("TOP 10 CANDIDATES BY RISK SCORE")
print("="*70)
for idx, (i, row) in enumerate(top_candidates_export.iterrows(), 1):
    print(f"{idx}. {row['id']}: Risk={row['risk_score']:.3f}, Degree={row['degree']}, Betweenness={row['betweenness']:.6f}")

print("\n" + "="*70)
print("VISUALIZATION GENERATION COMPLETE")
print("="*70)
print("\nGenerated 2 composite figures with 7 total visualizations")
print("(Note: Each figure demonstrates different discovery methodology)")

