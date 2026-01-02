#!/usr/bin/env python3
"""Generate summary titles for articles using extraction and summarization."""

import re
import sys
from pathlib import Path
from collections import Counter

# Add parent to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.services.database import Database


def extract_key_terms(text: str, max_terms: int = 5) -> list[str]:
    """Extract key terms from text using simple frequency analysis."""
    # Common stop words to ignore
    stop_words = {
        'the', 'a', 'an', 'is', 'are', 'was', 'were', 'be', 'been', 'being',
        'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could',
        'should', 'may', 'might', 'must', 'shall', 'can', 'need', 'dare',
        'ought', 'used', 'to', 'of', 'in', 'for', 'on', 'with', 'at', 'by',
        'from', 'as', 'into', 'through', 'during', 'before', 'after',
        'above', 'below', 'between', 'under', 'again', 'further', 'then',
        'once', 'here', 'there', 'when', 'where', 'why', 'how', 'all', 'each',
        'few', 'more', 'most', 'other', 'some', 'such', 'no', 'nor', 'not',
        'only', 'own', 'same', 'so', 'than', 'too', 'very', 'just', 'and',
        'but', 'if', 'or', 'because', 'until', 'while', 'this', 'that',
        'these', 'those', 'what', 'which', 'who', 'whom', 'it', 'its', 'i',
        'me', 'my', 'myself', 'we', 'our', 'you', 'your', 'he', 'him', 'his',
        'she', 'her', 'they', 'them', 'their', 'also', 'about', 'like',
        'want', 'know', 'think', 'get', 'make', 'use', 'using', 'used',
        '的', '是', '在', '了', '有', '和', '就', '不', '人', '都', '一', '這',
        '我', '你', '他', '她', '們', '個', '上', '來', '說', '為', '會', '那',
        '要', '去', '能', '也', '很', '但', '或', '與', '及', '等', '把', '被',
        # Artifacts to filter
        'cite', 'turn', 'search', 'citeturn', 'navlist', 'rest',
    }

    # Extract words (including CJK characters)
    words = re.findall(r'[a-zA-Z]{2,}|[\u4e00-\u9fff]+', text.lower())

    # Filter and count
    word_counts = Counter(w for w in words if w not in stop_words and len(w) > 1)

    # Get top terms
    return [word for word, _ in word_counts.most_common(max_terms)]


def clean_title(title: str) -> str:
    """Clean up a title - remove truncation markers, normalize."""
    # Remove trailing ellipsis or truncation
    title = re.sub(r'\.\.\.$', '', title)
    title = re.sub(r'…$', '', title)

    # Remove question marks at end if it's a question
    title = title.strip()

    return title


def extract_topic_phrase(text: str) -> str:
    """Extract a topic phrase from text - looks for noun phrases and key concepts."""
    # Common programming/tech terms to prioritize
    tech_terms = {
        'python', 'javascript', 'react', 'vue', 'node', 'docker', 'kubernetes',
        'api', 'sql', 'database', 'git', 'linux', 'windows', 'macos', 'aws',
        'azure', 'gcp', 'typescript', 'rust', 'golang', 'java', 'c++', 'css',
        'html', 'json', 'yaml', 'regex', 'http', 'https', 'graphql',
        'mongodb', 'postgresql', 'mysql', 'redis', 'nginx', 'webpack', 'vite',
        'pandas', 'numpy', 'pytorch', 'tensorflow', 'cuda', 'gpu', 'cpu',
        'llm', 'gpt', 'chatgpt', 'claude', 'openai', 'anthropic', 'ai', 'ml',
        'etf', 'stock', '股票', '投資', '基金', '債券', '配息', '殖利率',
        'vscode', 'vim', 'emacs', 'bash', 'shell', 'powershell', 'ssh', 'ftp',
        'latex', 'markdown', 'jupyter', 'notebook', 'excel', 'word', 'pdf',
    }

    text_lower = text.lower()

    # Find tech terms in text
    found_terms = []
    for term in tech_terms:
        if term in text_lower:
            found_terms.append(term)

    return found_terms


def clean_artifacts(text: str) -> str:
    """Remove citation artifacts and noise from text."""
    # Remove citation markers
    text = re.sub(r'[\ue200-\ue2ff]+', '', text)
    text = re.sub(r'cite\d*', '', text, flags=re.IGNORECASE)
    text = re.sub(r'turn\d*search\d*', '', text, flags=re.IGNORECASE)
    text = re.sub(r'navlist', '', text, flags=re.IGNORECASE)
    return text


def generate_summary_title(article: dict) -> str:
    """Generate a concise summary title for an article."""
    original_title = clean_artifacts(article.get('title', ''))
    explanation = clean_artifacts(article.get('explanation', '')[:1000])  # First 1000 chars
    category = article.get('category', '')

    # Extract key terms from content
    content_terms = extract_key_terms(explanation, 8)
    title_terms = extract_key_terms(original_title, 4)

    # Find domain-specific terms
    tech_in_title = extract_topic_phrase(original_title)
    tech_in_content = extract_topic_phrase(explanation)

    # Prioritize tech/domain terms
    priority_terms = list(set(tech_in_title + tech_in_content))[:3]

    # Combine with frequency-based terms
    all_terms = priority_terms + [t for t in content_terms if t.lower() not in [p.lower() for p in priority_terms]]

    # Take top 3-4 meaningful terms
    final_terms = all_terms[:4]

    if final_terms:
        # Format terms nicely
        formatted = []
        for term in final_terms:
            if re.match(r'^[\u4e00-\u9fff]+$', term):
                formatted.append(term)
            elif term.lower() in ['api', 'sql', 'css', 'html', 'json', 'yaml', 'http', 'https', 'gpu', 'cpu', 'llm', 'gpt', 'ai', 'ml', 'etf', 'aws', 'gcp']:
                formatted.append(term.upper())
            elif term.lower() in ['python', 'javascript', 'typescript', 'react', 'vue', 'node', 'docker', 'kubernetes', 'mongodb', 'postgresql', 'mysql', 'redis', 'nginx', 'pandas', 'numpy', 'pytorch', 'tensorflow', 'cuda', 'chatgpt', 'claude', 'openai']:
                formatted.append(term.title())
            else:
                formatted.append(term.title())

        summary = ' '.join(formatted)

        # Add action word based on content patterns
        action_patterns = [
            (r'how to|怎麼|如何', 'Guide:'),
            (r'error|bug|fix|問題|錯誤', 'Fixing'),
            (r'compare|vs|versus|比較', 'Comparing'),
            (r'install|setup|設定|安裝', 'Setup:'),
            (r'explain|what is|什麼是', ''),
        ]

        prefix = ''
        combined_text = (original_title + ' ' + explanation[:200]).lower()
        for pattern, action in action_patterns:
            if re.search(pattern, combined_text):
                prefix = action + ' ' if action else ''
                break

        return (prefix + summary)[:60].strip()

    # Fallback: clean up original title
    clean = clean_title(original_title)
    if len(clean) > 45:
        clean = clean[:45]
        # Find word boundary
        last_space = clean.rfind(' ')
        if last_space > 25:
            clean = clean[:last_space]
    return clean


def main():
    """Generate summary titles for all articles."""
    import argparse

    parser = argparse.ArgumentParser(description='Generate summary titles for articles')
    parser.add_argument('--limit', type=int, default=0, help='Limit number of articles to process (0=all)')
    parser.add_argument('--dry-run', action='store_true', help='Show what would be done without saving')
    parser.add_argument('--force', action='store_true', help='Regenerate titles even if they exist')
    args = parser.parse_args()

    db = Database()

    # Get articles to process
    if args.force:
        # Get all articles
        with db.get_connection() as conn:
            if args.limit:
                rows = conn.execute("SELECT * FROM articles LIMIT ?", (args.limit,)).fetchall()
            else:
                rows = conn.execute("SELECT * FROM articles").fetchall()
            articles = [dict(row) for row in rows]
    else:
        # Get only articles without summary titles
        articles = db.get_articles_without_summary(limit=args.limit if args.limit else 10000)

    print(f"Processing {len(articles)} articles...")

    if args.dry_run:
        print("\n=== DRY RUN - No changes will be saved ===\n")

    updated = 0
    for i, article in enumerate(articles):
        summary_title = generate_summary_title(article)

        if args.dry_run:
            print(f"[{article['id']}]")
            print(f"  Original: {article['title'][:70]}...")
            print(f"  Summary:  {summary_title}")
            print()
        else:
            db.update_summary_title(article['id'], summary_title)
            updated += 1

            if (i + 1) % 100 == 0:
                print(f"  Processed {i + 1}/{len(articles)}...")

    if not args.dry_run:
        print(f"\nUpdated {updated} articles with summary titles.")
    else:
        print(f"\nWould update {len(articles)} articles.")


if __name__ == '__main__':
    main()
