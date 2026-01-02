#!/usr/bin/env python3
"""
Verify and display statistics about the reclassification results.
"""

import json

def main():
    # Load the reclassification data
    with open('/home/sixigma/knowledge_map/reclassify_programming.json', 'r', encoding='utf-8') as f:
        data = json.load(f)

    summary = data['summary']
    reclassifications = data['reclassifications']

    print("="*80)
    print("RECLASSIFICATION VERIFICATION REPORT")
    print("="*80)
    print()

    # Overall statistics
    print("OVERALL STATISTICS")
    print("-" * 80)
    print(f"Total items analyzed: {summary['total_programming_items']}")
    print(f"Correctly classified: {summary['correctly_classified']} ({summary['correctly_classified']/summary['total_programming_items']*100:.1f}%)")
    print(f"Needs reclassification: {summary['needs_reclassification']} ({summary['needs_reclassification']/summary['total_programming_items']*100:.1f}%)")
    print()

    # Breakdown by target domain
    print("RECLASSIFICATION BY TARGET DOMAIN")
    print("-" * 80)
    domain_counts = summary['reclassification_by_domain']
    total_reclass = summary['needs_reclassification']

    for domain, count in sorted(domain_counts.items(), key=lambda x: x[1], reverse=True):
        percentage = count / total_reclass * 100
        print(f"{domain:30s} {count:4d} items ({percentage:5.1f}%)")
    print()

    # Confidence distribution
    print("CONFIDENCE DISTRIBUTION")
    print("-" * 80)
    high_conf = sum(1 for item in reclassifications if item['confidence'] == 'high')
    medium_conf = sum(1 for item in reclassifications if item['confidence'] == 'medium')

    print(f"High confidence:   {high_conf:4d} items ({high_conf/total_reclass*100:5.1f}%)")
    print(f"Medium confidence: {medium_conf:4d} items ({medium_conf/total_reclass*100:5.1f}%)")
    print()

    # Sample high-confidence reclassifications
    print("SAMPLE HIGH-CONFIDENCE RECLASSIFICATIONS")
    print("-" * 80)
    high_conf_items = [item for item in reclassifications if item['confidence'] == 'high']

    for domain in sorted(domain_counts.keys()):
        domain_items = [item for item in high_conf_items if item['suggested_domain'] == domain]
        if domain_items:
            print(f"\n{domain}:")
            for item in domain_items[:2]:  # Show 2 examples per domain
                print(f"  • {item['title'][:70]}...")
                print(f"    Keywords: {', '.join(item['matched_keywords'][:3])}")

    print()
    print("="*80)
    print(f"Full details available in: /home/sixigma/knowledge_map/reclassify_programming.json")
    print(f"Report available in: /home/sixigma/knowledge_map/RECLASSIFICATION_REPORT.md")
    print("="*80)

if __name__ == '__main__':
    main()
