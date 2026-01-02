#!/usr/bin/env python3
"""
Reclassify knowledge articles that are misclassified in the programming domain.
"""

import json
import re
from typing import Dict, List, Tuple

# Keywords for reclassification
RECLASSIFICATION_KEYWORDS = {
    '健康與運動': [
        '頭暈', '健康', '運動', '醫', '病', '地震', '睡眠', '身體', '體重',
        '健身', '鍛鍊', '肌肉', '飲食', '營養', '藥', '症狀', '治療'
    ],
    '投資與股市': [
        '利率', '殖利率', '股票', '投資', '公債', '聯準會', 'Fed', '股市',
        '債券', 'bond', 'stock', 'yield', '美債', '公司債', '利息', '配息',
        '價差', '資本利得', 'YTM', '買賣', '金融', '市場', '報酬'
    ],
    '經濟與政治': [
        '經濟', '政治', '政策', 'GDP', '政府', '財政', '貨幣',
        '總統', '選舉', '法律', '憲法', '國會', '行政'
    ],
    '軍事': [
        '口徑', '子彈', '槍', '軍事', '武器', '彈藥', '射擊',
        '手槍', '步槍', '霰彈', '火力', '防禦', '戰爭'
    ],
    '哲學': [
        '咒', '道教', '佛', '哲學', '宗教', '禪', '修行',
        '神', '靈', '信仰', '教義', '經文', '儒', '老子'
    ],
    '一般知識': [
        '遊戲', '旅遊', '美食', '電影', '音樂', '娛樂',
        '生活', '日常', '購物', '家庭'
    ]
}

# Programming keywords to confirm correct classification
PROGRAMMING_KEYWORDS = [
    'code', 'python', 'javascript', 'java', 'c++', 'linux', 'kernel',
    'arm', 'cpu', 'memory', 'algorithm', 'database', 'sql', 'api',
    'http', 'tcp', 'network', 'system', 'thread', 'process', '程式',
    '編程', '演算法', '資料庫', '網路', '伺服器', '函數', '變數',
    '陣列', 'git', 'docker', 'kubernetes', 'shell', 'bash', 'asic',
    'soc', 'chip', 'semiconductor', 'nvidia', 'amd', 'cpu', 'gpu',
    'serdes', 'pcie', 'ddr', 'hardware', '晶片', '半導體', '處理器',
    '記憶體', 'buildroot', 'qemu', 'wsl', 'compiler', 'gcc', 'llvm'
]

# Strong programming indicators (higher priority)
STRONG_PROGRAMMING_KEYWORDS = [
    'buildroot', 'qemu', 'linux kernel', 'gcc', 'llvm', 'compiler',
    'arm64', 'aarch64', 'wsl', 'docker', 'kubernetes', 'api',
    'serdes', 'pcie', 'ddr', 'asic', 'soc', 'gpu architecture',
    'cpu architecture', '編譯器', '核心', '驅動', '系統程式'
]


def check_text_for_keywords(text: str, keywords: List[str]) -> bool:
    """Check if any keyword appears in the text."""
    if not text:
        return False
    text_lower = text.lower()
    return any(keyword.lower() in text_lower for keyword in keywords)


def classify_item(item: Dict) -> Tuple[str, List[str]]:
    """
    Determine the correct domain for an item.
    Returns: (domain_name, matched_keywords)
    """
    title = item.get('title', '')
    question = item.get('original_question', '')
    explanation = item.get('explanation', '')

    # Combine all text for searching
    combined_text = f"{title} {question} {explanation}"

    # First, check for strong programming indicators
    # These override other classifications
    if check_text_for_keywords(combined_text, STRONG_PROGRAMMING_KEYWORDS):
        return '程式設計與電腦科學', []

    # Check for misclassification
    for domain, keywords in RECLASSIFICATION_KEYWORDS.items():
        matched = [kw for kw in keywords if kw.lower() in combined_text.lower()]
        if matched:
            # Double-check against programming keywords
            # If it has strong programming indicators, keep it in programming
            if check_text_for_keywords(combined_text, PROGRAMMING_KEYWORDS):
                # Count matches to determine priority
                programming_matches = sum(1 for kw in PROGRAMMING_KEYWORDS if kw.lower() in combined_text.lower())
                if programming_matches >= 3:  # Strong programming signal
                    return '程式設計與電腦科學', []
            return domain, matched

    # Check if it's actually programming-related
    if check_text_for_keywords(combined_text, PROGRAMMING_KEYWORDS):
        return '程式設計與電腦科學', []

    # Default to general knowledge if unclear
    return '一般知識', ['無明確分類關鍵字']


def main():
    print("Loading categorized.json...")
    with open('/home/sixigma/knowledge_map/extracted/categorized.json', 'r', encoding='utf-8') as f:
        data = json.load(f)

    categorized_items = data.get('categorized_items', {})
    programming_items = categorized_items.get('程式設計與電腦科學', [])
    print(f"Found {len(programming_items)} items in 程式設計與電腦科學 domain")

    reclassifications = []
    correct_classifications = 0

    for idx, item in enumerate(programming_items):
        new_domain, matched_keywords = classify_item(item)

        if new_domain != '程式設計與電腦科學':
            reclassifications.append({
                'item_id': item.get('id', f'unknown_{idx}'),
                'title': item.get('title', ''),
                'original_question': item.get('original_question', '')[:200],  # Truncate for readability
                'current_domain': '程式設計與電腦科學',
                'suggested_domain': new_domain,
                'matched_keywords': matched_keywords,
                'confidence': 'high' if len(matched_keywords) >= 2 else 'medium'
            })
        else:
            correct_classifications += 1

    # Group by suggested domain
    domain_counts = {}
    for item in reclassifications:
        domain = item['suggested_domain']
        domain_counts[domain] = domain_counts.get(domain, 0) + 1

    # Prepare output
    output = {
        'summary': {
            'total_programming_items': len(programming_items),
            'correctly_classified': correct_classifications,
            'needs_reclassification': len(reclassifications),
            'reclassification_by_domain': domain_counts
        },
        'reclassifications': reclassifications
    }

    # Save results
    output_file = '/home/sixigma/knowledge_map/reclassify_programming.json'
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(output, f, ensure_ascii=False, indent=2)

    print(f"\n{'='*60}")
    print("RECLASSIFICATION SUMMARY")
    print(f"{'='*60}")
    print(f"Total items in 程式設計與電腦科學: {len(programming_items)}")
    print(f"Correctly classified: {correct_classifications}")
    print(f"Need reclassification: {len(reclassifications)}")
    print(f"\nReclassification breakdown:")
    for domain, count in sorted(domain_counts.items(), key=lambda x: x[1], reverse=True):
        print(f"  {domain}: {count} items")
    print(f"\nDetailed results saved to: {output_file}")
    print(f"{'='*60}")

    # Show some examples
    if reclassifications:
        print("\nExample reclassifications (first 5):")
        for item in reclassifications[:5]:
            print(f"\n  Title: {item['title']}")
            print(f"  Current: {item['current_domain']}")
            print(f"  Suggested: {item['suggested_domain']}")
            print(f"  Keywords matched: {', '.join(item['matched_keywords'])}")
            print(f"  Question: {item['original_question'][:100]}...")


if __name__ == '__main__':
    main()
