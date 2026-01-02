#!/usr/bin/env python3
import json
from collections import Counter

with open('/home/sixigma/knowledge_map/extracted/part_05_extracted.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

print("=" * 60)
print("PART 05 KNOWLEDGE EXTRACTION SUMMARY")
print("=" * 60)

print("\n=== EXTRACTION METADATA ===")
print(f"Source file: {data['extraction_metadata']['source_file']}")
print(f"Extraction date: {data['extraction_metadata']['extraction_date']}")
print(f"Total conversations processed: {data['extraction_metadata']['total_conversations_processed']}")
print(f"Knowledge items extracted: {data['extraction_metadata']['knowledge_items_extracted']}")
print(f"Skipped conversations: {len(data['skipped_conversations'])}")
print(f"Uncertain items flagged: {len(data['uncertain_items'])}")

# Analyze confidence distribution
confidence_counts = Counter(item['confidence'] for item in data['knowledge_items'])
print("\n=== CONFIDENCE DISTRIBUTION ===")
for conf, count in sorted(confidence_counts.items(), key=lambda x: -x[1]):
    percentage = (count / len(data['knowledge_items'])) * 100
    print(f"  {conf:12s}: {count:4d} ({percentage:5.1f}%)")

# Analyze domain distribution
domain_counts = Counter(item['suggested_domain'] for item in data['knowledge_items'])
print("\n=== DOMAIN DISTRIBUTION (Top 10) ===")
for domain, count in domain_counts.most_common(10):
    percentage = (count / len(data['knowledge_items'])) * 100
    print(f"  {domain:20s}: {count:4d} ({percentage:5.1f}%)")

# Skip reason analysis
skip_reasons = Counter(item['reason'] for item in data['skipped_conversations'])
print("\n=== SKIP REASONS ===")
for reason, count in skip_reasons.items():
    print(f"  {reason}: {count}")

# Sample items from different domains
print("\n=== SAMPLE HIGH-CONFIDENCE ITEMS BY DOMAIN ===")
domains_shown = set()
for item in data['knowledge_items']:
    if item['confidence'] == 'high' and item['suggested_domain'] not in domains_shown:
        print(f"\n{item['suggested_domain'].upper()}:")
        print(f"  ID: {item['id']}")
        print(f"  Title: {item['title'][:70]}...")
        print(f"  Source: {item['source_conversation']['title']}")
        print(f"  Question: {len(item['original_question'])} chars")
        print(f"  Answer: {len(item['explanation'])} chars")
        domains_shown.add(item['suggested_domain'])
        if len(domains_shown) >= 8:
            break

print("\n" + "=" * 60)
print("EXTRACTION COMPLETE - OUTPUT FILE:")
print("/home/sixigma/knowledge_map/extracted/part_05_extracted.json")
print("=" * 60)
