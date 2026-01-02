#!/usr/bin/env python3
"""
Aggregate all extracted JSON files into a single unified JSON file.
Also analyze and report domain distribution.
"""

import json
from pathlib import Path
from collections import Counter

def main():
    # Define input and output paths
    extracted_dir = Path("/home/sixigma/knowledge_map/extracted")
    input_files = [
        "part_01_extracted.json",
        "part_02_extracted.json",
        "part_03_extracted.json",
        "part_04_extracted.json",
        "part_05_extracted.json"
    ]
    output_file = extracted_dir / "all_extracted.json"

    # Collect all knowledge items
    all_items = []
    domain_counter = Counter()

    print("Reading and processing JSON files...")
    print("=" * 60)

    for filename in input_files:
        filepath = extracted_dir / filename

        if not filepath.exists():
            print(f"WARNING: {filename} not found, skipping...")
            continue

        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)

        items = data.get('knowledge_items', [])
        item_count = len(items)

        print(f"{filename}: {item_count} items")

        # Collect items
        all_items.extend(items)

        # Count domains
        for item in items:
            domain = item.get('suggested_domain', 'unknown')
            domain_counter[domain] += 1

    print("=" * 60)
    print(f"\nTotal items collected: {len(all_items)}")

    # Create combined data structure
    combined_data = {
        "knowledge_items": all_items,
        "metadata": {
            "total_items": len(all_items),
            "source_files": input_files,
            "unique_domains": len(domain_counter)
        }
    }

    # Save combined file
    print(f"\nSaving combined data to: {output_file}")
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(combined_data, f, indent=2, ensure_ascii=False)

    # Print domain analysis
    print("\n" + "=" * 60)
    print("DOMAIN DISTRIBUTION ANALYSIS")
    print("=" * 60)

    # Sort domains by count (descending)
    sorted_domains = domain_counter.most_common()

    for domain, count in sorted_domains:
        percentage = (count / len(all_items)) * 100
        print(f"{domain:30s} : {count:4d} items ({percentage:5.2f}%)")

    print("=" * 60)
    print(f"\nTotal unique domains: {len(domain_counter)}")
    print(f"Total knowledge items: {len(all_items)}")
    print(f"\nOutput saved to: {output_file}")

if __name__ == "__main__":
    main()
