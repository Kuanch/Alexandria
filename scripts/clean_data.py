#!/usr/bin/env python3
"""Clean garbled citation markers and artifacts from the extracted data."""
import json
import re
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.config import settings


# Patterns to remove (ordered from most specific to least)
CLEANUP_PATTERNS = [
    # Citation markers: citeturn0search2, citeturn1search3, etc.
    r'citeturn\d+search\d+',
    r'citeturn\d+view\d+',
    r'citeturn\d+news\d+',

    # Chained turn references: turn0news41,turn0news42 or turn1search0turn1search1
    r'(?:turn\d+(?:news|search|view)\d+[\s,]*)+',

    # Standalone turn references with word boundaries
    r'\bturn\d+(?:search|news|view)\d+\b',
    r'\bturn\d+\b(?=\s*[,\]\)]|\s*$)',  # turn0 at end or before punctuation

    # Navigation artifacts - only exact matches
    r'\bnavlist\b',
    r'\bnavlist[A-Z][^\.]*(?:turn\d+[a-z]+\d+[\s,]*)+',  # navlistSome text with turn refs

    # Entity markers: entity["organization", "TSMC", 0]
    r'entity\s*\[\s*"[^"]*"\s*,\s*"[^"]*"\s*,\s*\d+\s*\]',

    # Source markers with brackets containing turn/cite
    r'\[\s*citeturn[^\]]*\]',
    r'\[\s*turn\d+[^\]]*\]',

    # Common GPT/OpenAI artifacts
    r'\boai_citation_attribution\b[^\s]*',

    # Chinese brackets containing turn/cite references
    r'【[^】]*(?:turn|cite)\d+[^】]*】',
    r'〔[^〕]*(?:turn|cite)\d+[^〕]*〕',

    # Empty parentheses/brackets left after cleaning
    r'\(\s*\)',
    r'\[\s*\]',
    r'【\s*】',
]

# Compile patterns for efficiency
COMPILED_PATTERNS = [re.compile(p, re.IGNORECASE) for p in CLEANUP_PATTERNS]


def clean_text(text: str) -> str:
    """Remove all artifact patterns from text."""
    if not text:
        return text

    result = text
    for pattern in COMPILED_PATTERNS:
        result = pattern.sub('', result)

    # Clean up multiple spaces
    result = re.sub(r'  +', ' ', result)

    # Clean up multiple newlines
    result = re.sub(r'\n{3,}', '\n\n', result)

    # Clean up spaces before punctuation
    result = re.sub(r'\s+([,.!?;:])', r'\1', result)

    return result.strip()


def show_preview(input_path: Path, num_samples: int = 10) -> dict:
    """Preview what would be cleaned without modifying files."""
    print(f"=== DRY RUN PREVIEW ===\n")
    print(f"Reading: {input_path}\n")

    with open(input_path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    # Get items list
    if isinstance(data, dict):
        if 'knowledge_items' in data:
            items = data['knowledge_items']
        elif 'items' in data:
            items = data['items']
        else:
            items = list(data.values())
    else:
        items = data

    samples_shown = 0
    patterns_found = {}

    for item in items:
        if not isinstance(item, dict):
            continue

        for field in ['explanation', 'original_question', 'title']:
            if field not in item or not item[field]:
                continue

            original = item[field]
            cleaned = clean_text(original)

            if cleaned != original:
                # Track patterns
                for i, pattern in enumerate(COMPILED_PATTERNS):
                    matches = pattern.findall(original)
                    if matches:
                        pattern_name = CLEANUP_PATTERNS[i][:40]
                        patterns_found[pattern_name] = patterns_found.get(pattern_name, 0) + len(matches)

                # Show sample
                if samples_shown < num_samples:
                    print(f"--- Item: {item.get('id', 'unknown')} | Field: {field} ---")
                    # Find and highlight the differences
                    for i, pattern in enumerate(COMPILED_PATTERNS):
                        for match in pattern.finditer(original):
                            start = max(0, match.start() - 30)
                            end = min(len(original), match.end() + 30)
                            context = original[start:end]
                            print(f"  REMOVE: ...{context}...")
                    print()
                    samples_shown += 1

    print(f"\n=== SUMMARY ===")
    print(f"Patterns that would be removed:")
    for pattern, count in sorted(patterns_found.items(), key=lambda x: -x[1]):
        print(f"  {count:4d}x  {pattern}")

    return patterns_found


def clean_json_file(input_path: Path, output_path: Path = None, dry_run: bool = False) -> dict:
    """Clean all text fields in the JSON file."""

    if dry_run:
        return show_preview(input_path)

    print(f"Reading: {input_path}")
    with open(input_path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    # Get items list
    if isinstance(data, dict):
        if 'knowledge_items' in data:
            items = data['knowledge_items']
        elif 'items' in data:
            items = data['items']
        else:
            items = list(data.values())
    else:
        items = data

    # Track cleaning stats
    total_items = 0
    items_cleaned = 0
    patterns_found = {}

    for item in items:
        if not isinstance(item, dict):
            continue

        total_items += 1
        item_was_cleaned = False

        # Fields to clean
        for field in ['explanation', 'original_question', 'title']:
            if field in item and item[field]:
                original = item[field]

                # Check which patterns match (for stats)
                for i, pattern in enumerate(COMPILED_PATTERNS):
                    matches = pattern.findall(original)
                    if matches:
                        pattern_name = CLEANUP_PATTERNS[i][:40]
                        patterns_found[pattern_name] = patterns_found.get(pattern_name, 0) + len(matches)

                cleaned = clean_text(original)
                if cleaned != original:
                    item[field] = cleaned
                    item_was_cleaned = True

        if item_was_cleaned:
            items_cleaned += 1

    # Save cleaned data
    output_path = output_path or input_path
    print(f"Writing: {output_path}")
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    return {
        'total_items': total_items,
        'items_cleaned': items_cleaned,
        'patterns_found': patterns_found,
    }


def main():
    """Main entry point."""
    import argparse

    parser = argparse.ArgumentParser(description="Clean gibberish from extracted JSON")
    parser.add_argument("--dry-run", action="store_true",
                        help="Preview changes without modifying files")
    parser.add_argument("--samples", type=int, default=10,
                        help="Number of samples to show in dry-run mode")
    args = parser.parse_args()

    input_file = settings.extracted_json_path

    if args.dry_run:
        print("DRY RUN MODE - No files will be modified\n")
        clean_json_file(input_file, dry_run=True)
        print("\nTo apply changes, run without --dry-run flag")
        return 0

    # Create backup before modifying
    backup_file = input_file.with_suffix('.json.bak')
    if not backup_file.exists():
        print(f"Creating backup: {backup_file}")
        import shutil
        shutil.copy(input_file, backup_file)
    else:
        print(f"Backup already exists: {backup_file}")

    # Clean the file
    stats = clean_json_file(input_file)

    print(f"\n=== Cleaning Complete ===")
    print(f"Total items: {stats['total_items']}")
    print(f"Items cleaned: {stats['items_cleaned']}")
    print(f"\nPatterns found and removed:")
    for pattern, count in sorted(stats['patterns_found'].items(), key=lambda x: -x[1]):
        print(f"  {count:4d}x  {pattern}")

    print(f"\nBackup saved to: {backup_file}")
    print(f"\nNow run: python scripts/init_db.py")
    print("to reload the cleaned data into the database.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
