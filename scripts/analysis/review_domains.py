#!/usr/bin/env python3
"""
Review and reclassify knowledge articles in specific domains.
Checks for misclassifications like:
- Programming content in health domain
- Investment content in economics domain
- Military content anywhere else
"""

import json
import re
from typing import Dict, List, Any
from collections import defaultdict

# Domains to review
TARGET_DOMAINS = [
    "經濟與政治",
    "健康與運動",
    "物理與科普",
    "哲學"
]

# All available domains for suggestions
ALL_DOMAINS = [
    "程式設計與電腦科學",
    "投資與股市",
    "經濟與政治",
    "健康與運動",
    "物理與科普",
    "哲學",
    "軍事",
    "一般知識"
]

# Keywords for detection
# Strong indicators that are rarely false positives
PROGRAMMING_KEYWORDS = [
    r'\bpython\b', r'\bjava\s+programming\b', r'\bjavascript\b', r'\bc\+\+\b', r'\bc#\b',
    r'\bcoding\b', r'\bprogramming\b', r'\balgorithm\s+(implementation|design)\b',
    r'\bfunction\s+(definition|call|parameter)\b', r'\bvariable\s+(declaration|assignment)\b',
    r'\bclass\s+(definition|inheritance)\b', r'\bapi\s+(endpoint|call|design)\b',
    r'\bframework\s+(development|library)\b', r'\bcompiler\b', r'\binterpreter\b',
    r'\bdebug\s+(mode|session|error)\b', r'\bgit\s+(commit|branch|merge|push|pull)\b',
    r'\bgithub\s+(repo|repository|pull request|pr|issue)\b',
    r'\bsoftware\s+(development|engineering|code)\b',
    r'\b程式設計\b', r'\b編程\b', r'\b代碼審查\b', r'\b函數定義\b',
    r'\breact\s+(component|hook|state)\b', r'\bvue\s+(component|directive)\b',
    r'\bangular\s+(module|component|service)\b', r'\bnode\.js\s+(server|application)\b',
    r'\bdocker\s+(container|image|compose)\b', r'\bkubernetes\s+(cluster|pod|deployment)\b',
    r'\baws\s+(lambda|ec2|s3)\b',
    r'\bdatabase\s+(query|schema|migration)\b', r'\bsql\s+(query|statement|injection)\b',
    r'\bmongodb\s+(collection|document)\b', r'\bredis\s+(cache|key)\b',
    r'\brest\s+api\b', r'\bgraphql\b', r'\bwebpack\b', r'\bbabel\b',
    r'\btypescript\b', r'\bnpm\s+(install|package)\b', r'\byarn\b'
]

INVESTMENT_KEYWORDS = [
    r'\b股票\b', r'\b基金\b', r'\b債券\b', r'\b投資\b', r'\b理財\b',
    r'\bstock\b', r'\binvest\b', r'\bportfolio\b', r'\btrading\b',
    r'\bequity\b', r'\bbond\b', r'\bmutual fund\b', r'\betf\b',
    r'\bdividend\b', r'\bcapital gain\b', r'\breturn on investment\b',
    r'\broi\b', r'\bhedge fund\b', r'\bventure capital\b',
    r'\b證券\b', r'\b期貨\b', r'\b選擇權\b', r'\b加密貨幣\b',
    r'\bcryptocurrency\b', r'\bbitcoin\b', r'\bethereum\b'
]

MILITARY_KEYWORDS = [
    r'\b軍事\b', r'\b武器\b', r'\b戰爭\b', r'\b軍隊\b', r'\b國防\b',
    r'\bmilitary\s+(operation|force|strategy|equipment)\b',
    r'\bweapon\s+(system|development|deployment)\b',
    r'\bwar\s+(strategy|campaign|theater|conflict)\b',
    r'\barmy\s+(division|corps|regiment)\b', r'\bnavy\s+(fleet|ship|carrier)\b',
    r'\bair\s+force\s+(squadron|wing|base)\b',
    r'\bdefense\s+(system|ministry|department|contractor)\b',
    r'\btank\s+(battalion|armor|division)\b', r'\bmissile\s+(defense|system|launch)\b',
    r'\bfighter\s+(jet|aircraft|squadron)\b', r'\bbomber\s+(aircraft|squadron)\b',
    r'\bsubmarine\s+(fleet|class|nuclear)\b', r'\bcombat\s+(operation|mission|zone)\b',
    r'\bmilitary\s+tactics\b', r'\bbattle\s+(strategy|field|ground)\b',
    r'\barmed\s+conflict\b', r'\bwarfare\b',
    r'\b坦克部隊\b', r'\b導彈系統\b', r'\b戰鬥機\b', r'\b潛艇\b', r'\b國防部\b'
]

HEALTH_KEYWORDS = [
    r'\b健康\b', r'\b運動\b', r'\b醫療\b', r'\b疾病\b', r'\b藥物\b',
    r'\bhealth\b', r'\bexercise\b', r'\bfitness\b', r'\bdiet\b',
    r'\bnutrition\b', r'\bmedical\b', r'\bdisease\b', r'\bsymptom\b',
    r'\btreatment\b', r'\bdoctor\b', r'\bhospital\b', r'\bmedicine\b'
]

PHYSICS_KEYWORDS = [
    r'\b物理\b', r'\b量子\b', r'\b相對論\b', r'\b力學\b', r'\b能量\b',
    r'\bphysics\b', r'\bquantum\b', r'\brelativity\b', r'\benergy\b',
    r'\bmatter\b', r'\bparticle\b', r'\bwave\b', r'\bforce\b',
    r'\bmotion\b', r'\bgravity\b', r'\belectromagnetic\b'
]

PHILOSOPHY_KEYWORDS = [
    r'\b哲學\b', r'\b倫理\b', r'\b道德\b', r'\b存在\b', r'\b認識論\b',
    r'\bphilosophy\b', r'\bethics\b', r'\bmoral\b', r'\bexistence\b',
    r'\bepistemology\b', r'\bmetaphysics\b', r'\blogic\b', r'\breason\b'
]

def load_categorized_data(filepath: str) -> Dict:
    """Load the categorized.json file and extract categorized_items."""
    with open(filepath, 'r', encoding='utf-8') as f:
        data = json.load(f)
    return data.get('categorized_items', {})

def check_keywords(text: str, keywords: List[str]) -> List[str]:
    """Check if any keywords match in the text (case-insensitive)."""
    matches = []
    text_lower = text.lower()
    for keyword in keywords:
        if re.search(keyword, text_lower, re.IGNORECASE):
            matches.append(keyword)
    return matches

def analyze_article(article: Dict, domain: str) -> Dict[str, Any]:
    """Analyze a single article for misclassification."""
    title = article.get('title', '')
    original_question = article.get('original_question', '')
    explanation = article.get('explanation', '')

    # Combine all text for analysis (limit explanation to prevent overwhelming)
    text = f"{title} {original_question} {explanation[:500]}".lower()

    issues = []

    # Check for programming content in non-programming domains
    # Require at least 2 different keyword matches to reduce false positives
    if domain != "程式設計與電腦科學":
        prog_matches = check_keywords(text, PROGRAMMING_KEYWORDS)
        if len(prog_matches) >= 2:
            issues.append({
                'type': 'programming_content',
                'matches': prog_matches[:5],  # Limit to first 5 matches
                'suggested_domain': '程式設計與電腦科學'
            })

    # Check for investment content in economics domain
    # Require at least 2 matches to suggest reclassification
    if domain == "經濟與政治":
        inv_matches = check_keywords(text, INVESTMENT_KEYWORDS)
        if len(inv_matches) >= 2:
            issues.append({
                'type': 'investment_content',
                'matches': inv_matches[:5],
                'suggested_domain': '投資與股市'
            })

    # Check for military content in any domain (except military domain)
    # Require at least 2 matches for military content
    if domain != "軍事":
        mil_matches = check_keywords(text, MILITARY_KEYWORDS)
        if len(mil_matches) >= 2:
            issues.append({
                'type': 'military_content',
                'matches': mil_matches[:5],
                'suggested_domain': '軍事'
            })

    # Verify health content in health domain
    # Only suggest reclassification if there are multiple programming indicators
    if domain == "健康與運動":
        health_matches = check_keywords(text, HEALTH_KEYWORDS)
        prog_matches = check_keywords(text, PROGRAMMING_KEYWORDS)
        if len(prog_matches) >= 2 and len(health_matches) == 0:
            issues.append({
                'type': 'not_health_content',
                'matches': prog_matches[:5],
                'suggested_domain': '程式設計與電腦科學'
            })

    # Verify physics content in physics domain
    if domain == "物理與科普":
        physics_matches = check_keywords(text, PHYSICS_KEYWORDS)
        prog_matches = check_keywords(text, PROGRAMMING_KEYWORDS)
        if len(prog_matches) >= 2 and len(physics_matches) == 0:
            issues.append({
                'type': 'not_physics_content',
                'matches': prog_matches[:5],
                'suggested_domain': '程式設計與電腦科學'
            })

    # Verify philosophy content in philosophy domain
    if domain == "哲學":
        phil_matches = check_keywords(text, PHILOSOPHY_KEYWORDS)
        prog_matches = check_keywords(text, PROGRAMMING_KEYWORDS)
        if len(prog_matches) >= 2 and len(phil_matches) == 0:
            issues.append({
                'type': 'not_philosophy_content',
                'matches': prog_matches[:5],
                'suggested_domain': '程式設計與電腦科學'
            })

    return {
        'article': article,
        'current_domain': domain,
        'issues': issues
    } if issues else None

def main():
    """Main function to review and reclassify articles."""
    print("Loading categorized data...")
    data = load_categorized_data('/home/sixigma/knowledge_map/extracted/categorized.json')

    results = {
        'summary': {
            'total_reviewed': 0,
            'total_issues': 0,
            'by_domain': {},
            'by_issue_type': defaultdict(int)
        },
        'misclassifications': []
    }

    print(f"\nReviewing {len(TARGET_DOMAINS)} domains...")

    for domain in TARGET_DOMAINS:
        print(f"\nAnalyzing domain: {domain}")

        if domain not in data:
            print(f"  ⚠ Domain not found in categorized.json")
            continue

        articles = data[domain]
        domain_issues = 0

        for article in articles:
            results['summary']['total_reviewed'] += 1

            result = analyze_article(article, domain)
            if result:
                results['misclassifications'].append(result)
                domain_issues += 1

                for issue in result['issues']:
                    results['summary']['by_issue_type'][issue['type']] += 1

        results['summary']['by_domain'][domain] = {
            'total_articles': len(articles),
            'issues_found': domain_issues
        }

        print(f"  Articles: {len(articles)}, Issues: {domain_issues}")

    results['summary']['total_issues'] = len(results['misclassifications'])

    # Convert defaultdict to dict for JSON serialization
    results['summary']['by_issue_type'] = dict(results['summary']['by_issue_type'])

    # Save results
    output_file = '/home/sixigma/knowledge_map/reclassify_others.json'
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    print(f"\n{'='*60}")
    print("SUMMARY")
    print(f"{'='*60}")
    print(f"Total articles reviewed: {results['summary']['total_reviewed']}")
    print(f"Total issues found: {results['summary']['total_issues']}")
    print(f"\nIssues by type:")
    for issue_type, count in results['summary']['by_issue_type'].items():
        print(f"  - {issue_type}: {count}")
    print(f"\nResults saved to: {output_file}")

    # Show some examples
    if results['misclassifications']:
        print(f"\n{'='*60}")
        print("EXAMPLES (first 10 issues)")
        print(f"{'='*60}")
        for i, item in enumerate(results['misclassifications'][:10], 1):
            print(f"\n{i}. {item['article']['title']}")
            print(f"   Current domain: {item['current_domain']}")
            for issue in item['issues']:
                print(f"   Issue: {issue['type']}")
                print(f"   Suggested: {issue['suggested_domain']}")
                print(f"   Matches: {', '.join(issue['matches'][:3])}")

if __name__ == "__main__":
    main()
