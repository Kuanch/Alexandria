#!/usr/bin/env python3
import json

with open('/home/sixigma/knowledge_map/extracted/categorized.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

categorized = data.get('categorized_items', {})
print("Domains in categorized_items:")
for domain, items in categorized.items():
    if isinstance(items, list):
        print(f"  {domain}: {len(items)} items")
    else:
        print(f"  {domain}: {type(items).__name__}")
