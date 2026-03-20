import json
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path

# Load the data
data_path = Path(__file__).parent / "V1" / "MC1.json"
with open(data_path, 'r', encoding='utf-8') as f:
    data = json.load(f)

# Examine structure
print("=" * 80)
print("DATA STRUCTURE ANALYSIS")
print("=" * 80)
print(f"Top-level keys: {list(data.keys())}")
print()

for key in list(data.keys())[:10]:
    value = data[key]
    if isinstance(value, (list, dict)):
        print(f"{key}: {type(value).__name__} with length {len(value)}")
        if isinstance(value, list) and len(value) > 0:
            print(f"  First item type: {type(value[0]).__name__}")
            if isinstance(value[0], dict):
                print(f"  First item keys: {list(value[0].keys())}")
    else:
        print(f"{key}: {type(value).__name__} = {value}")
print()

# Sample data if it's a list of records
if isinstance(data, dict):
    for key, value in data.items():
        if isinstance(value, list) and len(value) > 0:
            print(f"\n--- Sample from '{key}' ---")
            if isinstance(value[0], dict):
                print(f"Number of records: {len(value)}")
                print(f"Fields: {list(value[0].keys())}")
                print(f"First record: {value[0]}")
            break

