#!/usr/bin/env python3
"""
Show comprehensive statistics about all domains in the knowledge map.
"""

import json

def main():
    # Load the categorized data
    with open('/home/sixigma/knowledge_map/extracted/categorized.json', 'r', encoding='utf-8') as f:
        data = json.load(f)

    categorized_items = data.get('categorized_items', {})

    print("="*80)
    print("KNOWLEDGE MAP - DOMAIN DISTRIBUTION")
    print("="*80)
    print()

    # Calculate total
    total_items = sum(len(items) for items in categorized_items.values() if isinstance(items, list))

    print(f"Total Items: {total_items}")
    print()
    print("-" * 80)
    print(f"{'Domain':<30} {'Count':>10} {'Percentage':>12} {'Bar':>20}")
    print("-" * 80)

    # Sort by count (descending)
    domain_stats = []
    for domain, items in categorized_items.items():
        if isinstance(items, list):
            count = len(items)
            percentage = count / total_items * 100
            domain_stats.append((domain, count, percentage))

    domain_stats.sort(key=lambda x: x[1], reverse=True)

    for domain, count, percentage in domain_stats:
        bar_length = int(percentage / 2)  # Scale to fit
        bar = '█' * bar_length
        print(f"{domain:<30} {count:>10} {percentage:>11.1f}% {bar}")

    print("-" * 80)
    print()

    # Load reclassification data
    with open('/home/sixigma/knowledge_map/reclassify_programming.json', 'r', encoding='utf-8') as f:
        reclass_data = json.load(f)

    print("PROPOSED CHANGES TO PROGRAMMING DOMAIN")
    print("-" * 80)
    print(f"Current: 1,106 items")
    print(f"After reclassification: 975 items (-131 items, -11.8%)")
    print()

    reclass_summary = reclass_data['summary']['reclassification_by_domain']
    print("Items to be moved:")
    for target_domain, count in sorted(reclass_summary.items(), key=lambda x: x[1], reverse=True):
        print(f"  → {target_domain}: +{count} items")

    print()
    print("="*80)
    print("Files:")
    print("  - Source data: /home/sixigma/knowledge_map/extracted/categorized.json")
    print("  - Reclassification: /home/sixigma/knowledge_map/reclassify_programming.json")
    print("  - Report: /home/sixigma/knowledge_map/RECLASSIFICATION_REPORT.md")
    print("="*80)

if __name__ == '__main__':
    main()
