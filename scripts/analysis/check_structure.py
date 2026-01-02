#!/usr/bin/env python3
import json

with open('/home/sixigma/knowledge_map/extracted/categorized.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

print("Top-level keys:", list(data.keys()))
print("\nDomain counts:")
for key, value in data.items():
    if key not in ['metadata', 'domain_mapping']:
        if isinstance(value, list):
            print(f"  {key}: {len(value)} items")
        else:
            print(f"  {key}: {type(value).__name__}")
