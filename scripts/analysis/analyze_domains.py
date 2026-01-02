#!/usr/bin/env python3
"""
Analyze and reclassify knowledge articles in specific domains.
Checks for misclassifications like:
- Programming content in health domain
- Investment content in economics domain
- Military content in wrong domains
"""

import json
import re
from typing import Dict, List, Set
from collections import defaultdict

# Keywords for different actual topics
PROGRAMMING_KEYWORDS = {
    'python', 'javascript', 'java', 'c++', 'rust', 'golang', 'programming',
    'code', 'algorithm', 'api', 'framework', 'library', 'function', 'class',
    'debug', 'compile', 'syntax', 'git', 'github', 'docker', 'kubernetes',
    'database', 'sql', 'mongodb', 'redis', 'react', 'vue', 'angular',
    'node.js', 'typescript', 'html', 'css', 'webpack', 'npm', 'yarn',
    'linux', 'bash', 'shell', 'terminal', 'ide', 'vscode', 'vim',
    '程式', '程式碼', '編程', '代碼', '開發', '軟體', '軟件'
}

INVESTMENT_KEYWORDS = {
    'stock', 'bond', 'etf', 'mutual fund', 'portfolio', 'dividend',
    'investment', 'trading', 'broker', 'nasdaq', 'dow jones', 's&p 500',
    'cryptocurrency', 'bitcoin', 'ethereum', 'blockchain', 'defi',
    'roi', 'return on investment', 'asset allocation', 'diversification',
    '股票', '債券', '基金', '投資', '交易', '證券', '期貨', '選擇權',
    '加密貨幣', '比特幣', '以太幣', '區塊鏈', '投資組合', '股市'
}

MILITARY_KEYWORDS = {
    'military', 'weapon', 'tank', 'aircraft', 'missile', 'navy', 'army',
    'air force', 'soldier', 'combat', 'warfare', 'defense', 'strategy',
    'tactical', 'strategic', 'battalion', 'regiment', 'brigade', 'division',
    'f-16', 'f-35', 'stealth', 'radar', 'sonar', 'submarine', 'destroyer',
    '軍事', '武器', '坦克', '飛機', '導彈', '戰鬥', '戰爭', '國防',
    '戰略', '戰術', '軍隊', '海軍', '空軍', '陸軍'
}

HEALTH_KEYWORDS = {
    'health', 'medicine', 'doctor', 'hospital', 'disease', 'treatment',
    'nutrition', 'diet', 'exercise', 'fitness', 'workout', 'muscle',
    'protein', 'carbohydrate', 'vitamin', 'supplement', 'injury', 'pain',
    'therapy', 'diagnosis', 'symptom', 'prevention', 'wellness',
    '健康', '醫療', '醫生', '醫院', '疾病', '治療', '營養', '飲食',
    '運動', '健身', '肌肉', '蛋白質', '維生素', '補充劑', '傷害'
}

PHYSICS_KEYWORDS = {
    'physics', 'quantum', 'relativity', 'mechanics', 'thermodynamics',
    'electromagnetism', 'particle', 'atom', 'molecule', 'energy', 'force',
    'velocity', 'acceleration', 'gravity', 'mass', 'photon', 'electron',
    'wave', 'frequency', 'amplitude', 'laser', 'optics', 'nuclear',
    '物理', '量子', '相對論', '力學', '熱力學', '電磁', '粒子',
    '原子', '分子', '能量', '重力', '速度', '加速度', '光子', '電子'
}

PHILOSOPHY_KEYWORDS = {
    'philosophy', 'ethics', 'metaphysics', 'epistemology', 'logic',
    'ontology', 'existentialism', 'phenomenology', 'pragmatism',
    'rationalism', 'empiricism', 'morality', 'virtue', 'justice',
    'plato', 'aristotle', 'kant', 'nietzsche', 'descartes', 'hume',
    '哲學', '倫理', '形而上學', '認識論', '邏輯', '本體論',
    '存在主義', '現象學', '實用主義', '理性主義', '經驗主義'
}

ECONOMICS_KEYWORDS = {
    'economics', 'economy', 'gdp', 'inflation', 'deflation', 'recession',
    'fiscal policy', 'monetary policy', 'central bank', 'interest rate',
    'supply', 'demand', 'market', 'competition', 'monopoly', 'capitalism',
    'socialism', 'trade', 'export', 'import', 'tariff', 'subsidy',
    '經濟', '通貨膨脹', '通縮', '衰退', '財政政策', '貨幣政策',
    '中央銀行', '利率', '供給', '需求', '市場', '競爭', '貿易'
}

POLITICS_KEYWORDS = {
    'politics', 'government', 'democracy', 'republic', 'election', 'vote',
    'parliament', 'congress', 'president', 'minister', 'policy', 'law',
    'constitution', 'legislation', 'regulation', 'party', 'campaign',
    'diplomacy', 'foreign policy', 'treaty', 'alliance', 'sanctions',
    '政治', '政府', '民主', '選舉', '投票', '國會', '總統', '部長',
    '法律', '憲法', '立法', '政策', '外交', '條約', '聯盟', '制裁'
}


def count_keywords(text: str, keywords: Set[str]) -> int:
    """Count occurrences of keywords in text (case-insensitive)."""
    text_lower = text.lower()
    count = 0
    for keyword in keywords:
        # Use word boundaries for English words, direct match for Chinese
        if keyword.isascii():
            pattern = r'\b' + re.escape(keyword.lower()) + r'\b'
            count += len(re.findall(pattern, text_lower))
        else:
            count += text_lower.count(keyword)
    return count


def detect_topic(item: Dict) -> Dict[str, int]:
    """Detect various topics in an article based on keywords."""
    # Combine all text fields
    text_parts = []
    text_parts.append(item.get('title', ''))
    text_parts.append(item.get('original_question', ''))
    text_parts.append(item.get('explanation', ''))

    combined_text = ' '.join(text_parts)

    # Count keywords for each topic
    scores = {
        'programming': count_keywords(combined_text, PROGRAMMING_KEYWORDS),
        'investment': count_keywords(combined_text, INVESTMENT_KEYWORDS),
        'military': count_keywords(combined_text, MILITARY_KEYWORDS),
        'health': count_keywords(combined_text, HEALTH_KEYWORDS),
        'physics': count_keywords(combined_text, PHYSICS_KEYWORDS),
        'philosophy': count_keywords(combined_text, PHILOSOPHY_KEYWORDS),
        'economics': count_keywords(combined_text, ECONOMICS_KEYWORDS),
        'politics': count_keywords(combined_text, POLITICS_KEYWORDS),
    }

    return scores


def analyze_categorization(data: Dict) -> Dict:
    """Analyze categorization and find misclassifications."""

    target_domains = ['經濟與政治', '健康與運動', '物理與科普', '哲學']

    misclassifications = {
        'summary': {
            'total_checked': 0,
            'potential_issues': 0
        },
        'by_domain': {},
        'details': []
    }

    for domain_name in target_domains:
        if domain_name not in data:
            print(f"Warning: Domain '{domain_name}' not found in data")
            continue

        # Domain is directly a list of items
        items = data[domain_name]
        if not isinstance(items, list):
            print(f"Warning: Domain '{domain_name}' is not a list")
            continue

        print(f"\nAnalyzing domain: {domain_name}")
        print(f"Total items: {len(items)}")

        domain_issues = []

        for idx, item in enumerate(items):
            misclassifications['summary']['total_checked'] += 1

            scores = detect_topic(item)

            # Determine if misclassified based on domain
            is_misclassified = False
            reasons = []

            if domain_name == '經濟與政治':
                # Should be economics/politics, not programming/health/military
                if scores['programming'] > 5:
                    is_misclassified = True
                    reasons.append(f"High programming score: {scores['programming']}")
                if scores['health'] > 5 and scores['economics'] < 3 and scores['politics'] < 3:
                    is_misclassified = True
                    reasons.append(f"High health score: {scores['health']}")
                if scores['military'] > 5 and scores['politics'] < 3:
                    is_misclassified = True
                    reasons.append(f"High military score: {scores['military']}")
                # Investment is fine in economics

            elif domain_name == '健康與運動':
                # Should be health/fitness, not programming/economics/military
                if scores['programming'] > 5:
                    is_misclassified = True
                    reasons.append(f"High programming score: {scores['programming']}")
                if scores['economics'] > 5 and scores['health'] < 3:
                    is_misclassified = True
                    reasons.append(f"High economics score: {scores['economics']}")
                if scores['investment'] > 5 and scores['health'] < 3:
                    is_misclassified = True
                    reasons.append(f"High investment score: {scores['investment']}")
                if scores['military'] > 5 and scores['health'] < 3:
                    is_misclassified = True
                    reasons.append(f"High military score: {scores['military']}")

            elif domain_name == '物理與科普':
                # Should be physics/science, not programming/investment
                if scores['programming'] > 5 and scores['physics'] < 3:
                    is_misclassified = True
                    reasons.append(f"High programming score: {scores['programming']}")
                if scores['investment'] > 5 and scores['physics'] < 3:
                    is_misclassified = True
                    reasons.append(f"High investment score: {scores['investment']}")
                if scores['military'] > 5 and scores['physics'] < 3:
                    is_misclassified = True
                    reasons.append(f"High military score: {scores['military']}")

            elif domain_name == '哲學':
                # Should be philosophy, not programming/investment/military
                if scores['programming'] > 5 and scores['philosophy'] < 3:
                    is_misclassified = True
                    reasons.append(f"High programming score: {scores['programming']}")
                if scores['investment'] > 5 and scores['philosophy'] < 3:
                    is_misclassified = True
                    reasons.append(f"High investment score: {scores['investment']}")
                if scores['military'] > 5 and scores['philosophy'] < 3:
                    is_misclassified = True
                    reasons.append(f"High military score: {scores['military']}")

            if is_misclassified:
                misclassifications['summary']['potential_issues'] += 1
                issue_detail = {
                    'index': idx,
                    'id': item.get('id', 'No ID'),
                    'title': item.get('title', 'No title'),
                    'conversation_id': item.get('source_conversation', {}).get('conversation_id', ''),
                    'current_domain': domain_name,
                    'scores': scores,
                    'reasons': reasons,
                    'suggested_domain': suggest_domain(scores, domain_name)
                }
                domain_issues.append(issue_detail)
                misclassifications['details'].append(issue_detail)

        misclassifications['by_domain'][domain_name] = {
            'total_items': len(items),
            'issues_found': len(domain_issues),
            'issues': domain_issues
        }

        print(f"Issues found: {len(domain_issues)}")

    return misclassifications


def suggest_domain(scores: Dict[str, int], current_domain: str) -> str:
    """Suggest appropriate domain based on scores."""
    # Find the highest scoring topic
    max_score = max(scores.values())
    if max_score == 0:
        return "Unknown - needs manual review"

    max_topics = [topic for topic, score in scores.items() if score == max_score]

    # Map topics to domains
    topic_to_domain = {
        'programming': '科技與編程 (or create new tech domain)',
        'investment': '投資理財 (or Economics if general)',
        'military': '軍事 (or Politics if geopolitical)',
        'health': '健康與運動',
        'physics': '物理與科普',
        'philosophy': '哲學',
        'economics': '經濟與政治',
        'politics': '經濟與政治'
    }

    suggestions = [topic_to_domain.get(topic, topic) for topic in max_topics]
    return ' or '.join(suggestions)


def main():
    print("Loading categorized.json...")
    with open('/home/sixigma/knowledge_map/extracted/categorized.json', 'r', encoding='utf-8') as f:
        data = json.load(f)

    # Extract categorized_items
    if 'categorized_items' in data:
        data = data['categorized_items']

    print("Analyzing categorization...")
    results = analyze_categorization(data)

    print("\n" + "="*80)
    print("ANALYSIS SUMMARY")
    print("="*80)
    print(f"Total items checked: {results['summary']['total_checked']}")
    print(f"Potential misclassifications found: {results['summary']['potential_issues']}")
    print()

    for domain, info in results['by_domain'].items():
        print(f"{domain}: {info['issues_found']}/{info['total_items']} potential issues")

    print("\n" + "="*80)
    print("DETAILED FINDINGS")
    print("="*80)

    for domain, info in results['by_domain'].items():
        if info['issues_found'] > 0:
            print(f"\n{domain}:")
            for issue in info['issues'][:5]:  # Show first 5 of each domain
                print(f"\n  [{issue['index']}] ID: {issue['id']}")
                print(f"      Title: {issue['title'][:80]}...")
                print(f"      Conversation: {issue['conversation_id']}")
                print(f"      Reasons: {', '.join(issue['reasons'])}")
                print(f"      Suggested: {issue['suggested_domain']}")

            if info['issues_found'] > 5:
                print(f"\n  ... and {info['issues_found'] - 5} more issues")

    # Save results
    output_path = '/home/sixigma/knowledge_map/reclassify_others.json'
    print(f"\n\nSaving results to {output_path}...")
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    print("Done!")


if __name__ == '__main__':
    main()
