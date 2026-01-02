#!/usr/bin/env python3
"""
Script to reclassify items from "一般知識" (General Knowledge) domain
to more specific domains based on content analysis.
"""

import json
import re
from typing import Dict, List, Tuple

# Domain mapping with keywords
DOMAIN_KEYWORDS = {
    '程式設計與電腦科學': [
        # Programming languages
        'python', 'c++', 'java', 'javascript', 'code', 'programming', 'function',
        'class', 'algorithm', 'data structure', 'compiler', 'debug',
        # Computer science
        'computer', 'linux', 'arm', 'cpu', 'gpu', 'memory', 'cache', 'thread',
        'process', 'kernel', 'driver', 'software', 'hardware', 'api',
        # Databases & networking
        'database', 'sql', 'network', 'tcp', 'ip', 'http', 'server', 'client',
        # System design
        'cmake', 'git', 'github', 'docker', 'container', 'build', 'compile',
        'risc-v', 'x86', 'axi', 'opencl', 'cuda', 'qemu', 'buildroot',
        # Chinese terms
        '程式', '軟體', '硬體', '演算法', '資料結構', '編譯', '核心', '驅動',
        '伺服器', '網路', '快取', '執行緒', '處理器', 'cmake', 'latex'
    ],

    '經濟與政治': [
        'economy', 'economic', 'policy', 'politics', 'political', 'government',
        'election', 'president', 'congress', 'legislation', 'tariff', 'trade',
        'gdp', 'inflation', 'recession', 'republican', 'democrat',
        '經濟', '政治', '政府', '選舉', '總統', '立法', '國會', '關稅', '貿易',
        '柯文哲', '蔡英文', '民眾黨', '羈押', '賄賂', '政治人物', '支持者'
    ],

    '投資與股市': [
        'stock', 'investment', 'trading', 'market', 'portfolio', 'bond',
        'dividend', 'share', 'equity', 'capital', 'fund', 'etf',
        'mediatek', '聯發科', 'asic', 'revenue', 'earnings', 'margin',
        '投資', '股市', '股票', '債券', '配息', '證券', '營收', '毛利',
        '年報', '財報', '市佔', 'rsu', 'firstrade', 'ibkr'
    ],

    '健康與運動': [
        'health', 'exercise', 'medical', 'disease', 'symptom', 'treatment',
        'medicine', 'doctor', 'hospital', 'nutrition', 'diet', 'vitamin',
        'sleep', 'fitness', 'workout', 'muscle', 'injury',
        '健康', '運動', '醫療', '疾病', '症狀', '治療', '藥物', '醫生',
        '營養', '飲食', '睡眠', '健身', '肌肉', '受傷', '退黑激素',
        '醉茄', 'finasteride', '雄性禿', '便秘', '腸胃', '失智',
        '拳擊', '拳套', '沙包', 'gaba', '芝麻素', 'proscar', '舒敏寧'
    ],

    '物理與科普': [
        'physics', 'mathematics', 'science', 'theory', 'quantum', 'relativity',
        'energy', 'force', 'wave', 'particle', 'chemistry', 'biology',
        'astronomy', 'universe', 'planet', 'star', 'light', 'sound',
        '物理', '數學', '科學', '理論', '能量', '力', '波', '粒子',
        '化學', '生物', '天文', '宇宙', '星球', '光', '聲音',
        '無線電', 'wifi', '藍芽', '頻率', '電場', '天線', '電壓',
        '電流', '毫安培', '庫倫', '曼德拉效應', '未解之謎', '降雨機率'
    ],

    '哲學': [
        'philosophy', 'religion', 'buddhism', 'taoism', 'meditation',
        'consciousness', 'existence', 'ethics', 'morality', 'logic',
        '哲學', '宗教', '佛教', '道教', '禪修', '意識', '存在',
        '倫理', '道德', '邏輯', '金剛經', '三官經', '金光咒',
        '如來', '眾生', '慾望', '執著', '八苦', '有為法', '紅樓夢',
        '八字', '命盤', '十神', '神煞', '紫微斗數', '命格', '姓名學'
    ],

    '軍事': [
        'military', 'weapon', 'gun', 'rifle', 'missile', 'aircraft',
        'tank', 'navy', 'army', 'defense', 'war', 'combat', 'strategy',
        '軍事', '武器', '槍', '飛彈', '戰機', '坦克', '海軍', '陸軍',
        '國防', '戰爭', '作戰', '戰略', '雄風', '紅旗', '驅逐艦',
        '052', 'aim-120', 'amraam', 'sniper atp', '無人機'
    ]
}

def load_categorized_data(filepath: str) -> Dict:
    """Load categorized.json file"""
    with open(filepath, 'r', encoding='utf-8') as f:
        return json.load(f)

def calculate_domain_score(text: str, keywords: List[str]) -> float:
    """
    Calculate relevance score for a domain based on keyword matching.
    Returns a score between 0 and 1.
    """
    text_lower = text.lower()
    matches = 0
    total_keywords = len(keywords)

    for keyword in keywords:
        if keyword.lower() in text_lower:
            matches += 1

    return matches / total_keywords if total_keywords > 0 else 0

def analyze_item(item: Dict) -> Tuple[str, float, Dict[str, float]]:
    """
    Analyze an item and determine its best-fit domain.

    Returns:
        - Best domain name
        - Confidence score
        - All domain scores
    """
    # Combine all text fields for analysis
    text_parts = []

    if 'title' in item:
        text_parts.append(item['title'])
    if 'summary' in item:
        text_parts.append(item['summary'])
    if 'tags' in item and isinstance(item['tags'], list):
        text_parts.extend(item['tags'])
    if 'content' in item:
        text_parts.append(item['content'])

    combined_text = ' '.join(str(part) for part in text_parts if part)

    # Calculate scores for each domain
    domain_scores = {}
    for domain, keywords in DOMAIN_KEYWORDS.items():
        score = calculate_domain_score(combined_text, keywords)
        if score > 0:
            domain_scores[domain] = score

    # Find best match
    if domain_scores:
        best_domain = max(domain_scores.items(), key=lambda x: x[1])
        return best_domain[0], best_domain[1], domain_scores
    else:
        return '一般知識', 0.0, {}

def reclassify_general_knowledge(data: Dict, min_confidence: float = 0.01) -> Dict:
    """
    Reclassify items from '一般知識' to more specific domains.

    Args:
        data: The categorized data dictionary
        min_confidence: Minimum confidence score to reclassify (0-1)

    Returns:
        Dictionary with reclassification results
    """
    general_items = data.get('categorized_items', {}).get('一般知識', [])

    reclassifications = {
        'total_analyzed': len(general_items),
        'reclassified': [],
        'remain_general': [],
        'domain_counts': {}
    }

    for item in general_items:
        best_domain, confidence, all_scores = analyze_item(item)

        item_result = {
            'id': item.get('id', 'unknown'),
            'title': item.get('title', 'Untitled')[:100],
            'original_domain': '一般知識',
            'suggested_domain': best_domain,
            'confidence': round(confidence, 4),
            'all_scores': {k: round(v, 4) for k, v in all_scores.items()}
        }

        # If confidence is high enough and domain is not general, reclassify
        if confidence >= min_confidence and best_domain != '一般知識':
            reclassifications['reclassified'].append(item_result)

            # Count by domain
            if best_domain not in reclassifications['domain_counts']:
                reclassifications['domain_counts'][best_domain] = 0
            reclassifications['domain_counts'][best_domain] += 1
        else:
            reclassifications['remain_general'].append(item_result)

    return reclassifications

def main():
    """Main execution function"""
    input_file = '/home/sixigma/knowledge_map/extracted/categorized.json'
    output_file = '/home/sixigma/knowledge_map/reclassify_general.json'

    print("Loading categorized data...")
    data = load_categorized_data(input_file)

    print(f"Analyzing {len(data['categorized_items']['一般知識'])} items in '一般知識' domain...")
    results = reclassify_general_knowledge(data, min_confidence=0.01)

    print(f"\nAnalysis complete!")
    print(f"Total analyzed: {results['total_analyzed']}")
    print(f"Reclassified: {len(results['reclassified'])}")
    print(f"Remain general: {len(results['remain_general'])}")

    print("\nReclassification by domain:")
    for domain, count in sorted(results['domain_counts'].items(), key=lambda x: x[1], reverse=True):
        print(f"  {domain}: {count}")

    # Show some examples
    print("\n" + "="*80)
    print("Sample reclassifications (top 10):")
    print("="*80)
    for i, item in enumerate(results['reclassified'][:10], 1):
        print(f"\n{i}. Title: {item['title']}")
        print(f"   From: {item['original_domain']} → To: {item['suggested_domain']}")
        print(f"   Confidence: {item['confidence']:.4f}")
        if item['all_scores']:
            print(f"   Scores: {item['all_scores']}")

    # Save results
    print(f"\nSaving results to {output_file}...")
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    print("Done!")

if __name__ == '__main__':
    main()
