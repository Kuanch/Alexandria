#!/usr/bin/env python3
import json

with open('/home/sixigma/knowledge_map/reclassify_programming.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

reclassifications = data['reclassifications']

# Group by domain
by_domain = {}
for item in reclassifications:
    domain = item['suggested_domain']
    if domain not in by_domain:
        by_domain[domain] = []
    by_domain[domain].append(item)

print("="*80)
print("EXAMPLE RECLASSIFICATIONS BY DOMAIN")
print("="*80)

for domain, items in sorted(by_domain.items()):
    print(f"\n{'='*80}")
    print(f"{domain} ({len(items)} items)")
    print('='*80)

    # Show first 3 examples
    for i, item in enumerate(items[:3], 1):
        print(f"\n[Example {i}]")
        print(f"Title: {item['title'][:100]}...")
        print(f"Question: {item['original_question'][:150]}...")
        print(f"Keywords: {', '.join(item['matched_keywords'][:5])}")
        print(f"Confidence: {item['confidence']}")
