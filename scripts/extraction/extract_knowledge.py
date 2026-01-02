#!/usr/bin/env python3
import json
import re
from datetime import datetime

def extract_text_from_message(message_data):
    """Extract text content from a message."""
    content = message_data.get('message', {}).get('content', {})
    if isinstance(content, dict):
        parts = content.get('parts', [])
        if parts:
            return ' '.join(str(p) for p in parts if p)
    return ""

def is_substantial_content(text, length_threshold=200):
    """Check if content is substantial enough to extract."""
    if not text or len(text.strip()) < length_threshold:
        return False

    # Skip trivial patterns
    trivial_patterns = [
        r'^(hi|hello|hey|thanks|thank you|ok|okay|sure|yes|no)\s*[!.?]*$',
        r'^翻译|^translate',
    ]

    text_lower = text.lower().strip()
    for pattern in trivial_patterns:
        if re.match(pattern, text_lower):
            return False

    return True

def extract_qa_pairs(mapping):
    """Extract Q&A pairs from conversation mapping."""
    qa_pairs = []

    # Sort by creation time to maintain conversation order
    sorted_messages = sorted(
        [(k, v) for k, v in mapping.items() if v.get('message')],
        key=lambda x: x[1].get('message', {}).get('create_time') or 0
    )

    current_question = None
    current_answer = []

    for msg_id, msg_data in sorted_messages:
        message = msg_data.get('message', {})
        author_role = message.get('author', {}).get('role', '')
        text = extract_text_from_message(msg_data)

        if not text:
            continue

        if author_role == 'user':
            # Save previous Q&A if exists
            if current_question and current_answer:
                answer_text = '\n\n'.join(current_answer)
                if is_substantial_content(current_question) or is_substantial_content(answer_text):
                    qa_pairs.append({
                        'question': current_question,
                        'answer': answer_text
                    })

            # Start new Q&A
            current_question = text
            current_answer = []

        elif author_role == 'assistant':
            current_answer.append(text)

    # Don't forget the last Q&A
    if current_question and current_answer:
        answer_text = '\n\n'.join(current_answer)
        if is_substantial_content(current_question) or is_substantial_content(answer_text):
            qa_pairs.append({
                'question': current_question,
                'answer': answer_text
            })

    return qa_pairs

def determine_domain_and_topics(question, answer):
    """Suggest domain and topics based on content."""
    text = (question + ' ' + answer).lower()

    domains = {
        'programming': ['python', 'javascript', 'code', 'function', 'algorithm', 'programming', 'debug', '程序', '代碼', '函數', '演算法'],
        'systems': ['linux', 'docker', 'kernel', '系統', 'wsl', 'server', 'network', 'architecture'],
        'cs_theory': ['complexity', 'data structure', 'graph', 'tree', 'algorithm', 'computation', '複雜度', '資料結構'],
        'investment': ['stock', 'investment', 'portfolio', 'bond', 'fund', '投資', '股票', '債券', '基金', 'trading'],
        'economics': ['economy', 'market', 'inflation', 'gdp', '經濟', '市場', 'monetary', 'fiscal'],
        'health': ['health', 'exercise', 'muscle', 'fitness', 'nutrition', '健康', '運動', '肌肉', '營養'],
        'science': ['physics', 'chemistry', 'biology', 'quantum', '物理', '化學', '生物', 'experiment'],
        'philosophy': ['philosophy', 'ethics', 'logic', 'metaphysics', '哲學', '倫理', '邏輯'],
        'military': ['military', 'strategy', 'warfare', 'tactical', '軍事', '戰略', '戰術'],
        'mathematics': ['math', 'equation', 'proof', 'theorem', 'calculus', '數學', '方程', '定理', '微積分'],
        'language': ['language', 'grammar', 'translation', '語言', '文法', '翻譯', 'linguistic'],
    }

    matched_domains = []
    for domain, keywords in domains.items():
        if any(keyword in text for keyword in keywords):
            matched_domains.append(domain)

    if not matched_domains:
        # Analyze content characteristics
        if len(answer) > 1000 and any(term in text for term in ['explain', 'because', 'therefore', '因為', '所以', '原理']):
            matched_domains.append('explanation')
        else:
            matched_domains.append('general')

    # Extract potential topics (simple keyword extraction)
    topics = matched_domains[:2] if matched_domains else ['general']

    return matched_domains[0] if matched_domains else 'general', topics

def assess_confidence(question, answer):
    """Assess the confidence level of the knowledge item."""
    # High confidence: long, detailed answers with structure
    if len(answer) > 1500 and any(marker in answer for marker in ['1.', '2.', '3.', '一、', '二、', '###', '**']):
        return 'high'

    # Medium confidence: substantial content
    if len(answer) > 500:
        return 'medium'

    # Uncertain: shorter or less structured
    return 'uncertain'

def should_skip_conversation(conv):
    """Determine if a conversation should be skipped."""
    title = conv.get('title', '').lower()

    # Skip patterns
    skip_patterns = [
        r'^(hi|hello|hey|test)',
        r'^new chat',
        r'^untitled',
    ]

    for pattern in skip_patterns:
        if re.match(pattern, title):
            return True, "trivial title"

    # Check if conversation has substantial content
    mapping = conv.get('mapping', {})
    if not mapping or len(mapping) < 2:
        return True, "too short"

    return False, None

def process_conversations(input_file, output_file):
    """Main processing function."""
    print(f"Reading {input_file}...")

    with open(input_file, 'r', encoding='utf-8') as f:
        conversations = json.load(f)

    print(f"Loaded {len(conversations)} conversations")

    knowledge_items = []
    skipped_conversations = []
    uncertain_items = []
    item_counter = 1

    for idx, conv in enumerate(conversations):
        if (idx + 1) % 10 == 0:
            print(f"Processing conversation {idx+1}/{len(conversations)}...")

        # Check if should skip
        should_skip, skip_reason = should_skip_conversation(conv)
        if should_skip:
            skipped_conversations.append({
                'title': conv.get('title', 'Untitled'),
                'reason': skip_reason
            })
            continue

        # Extract Q&A pairs
        mapping = conv.get('mapping', {})
        qa_pairs = extract_qa_pairs(mapping)

        if not qa_pairs:
            skipped_conversations.append({
                'title': conv.get('title', 'Untitled'),
                'reason': "no substantial Q&A"
            })
            continue

        # Process each Q&A pair
        for qa in qa_pairs:
            question = qa['question']
            answer = qa['answer']

            # Generate title (first 50 chars of question)
            title = question[:50] + '...' if len(question) > 50 else question

            # Determine domain and topics
            domain, topics = determine_domain_and_topics(question, answer)

            # Assess confidence
            confidence = assess_confidence(question, answer)

            knowledge_item = {
                'id': f'p5_{item_counter:03d}',
                'title': title,
                'original_question': question,
                'explanation': answer,
                'suggested_domain': domain,
                'suggested_topics': topics,
                'source_conversation': {
                    'title': conv.get('title', 'Untitled'),
                    'conversation_id': conv.get('conversation_id', ''),
                    'create_time': conv.get('create_time', 0)
                },
                'confidence': confidence
            }

            knowledge_items.append(knowledge_item)

            # Track uncertain items
            if confidence == 'uncertain':
                uncertain_items.append({
                    'title': title,
                    'brief_description': question[:100] + '...' if len(question) > 100 else question,
                    'reason_for_uncertainty': 'short or less structured answer'
                })

            item_counter += 1

    # Prepare output
    output = {
        'extraction_metadata': {
            'source_file': 'conversations_part_05_of_05.json',
            'extraction_date': '2025-12-31',
            'total_conversations_processed': len(conversations),
            'knowledge_items_extracted': len(knowledge_items)
        },
        'knowledge_items': knowledge_items,
        'skipped_conversations': skipped_conversations,
        'uncertain_items': uncertain_items
    }

    # Write output
    print(f"\nWriting output to {output_file}...")
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(output, f, ensure_ascii=False, indent=2)

    print(f"\nExtraction complete!")
    print(f"Total conversations: {len(conversations)}")
    print(f"Knowledge items extracted: {len(knowledge_items)}")
    print(f"Skipped conversations: {len(skipped_conversations)}")
    print(f"Uncertain items: {len(uncertain_items)}")

if __name__ == '__main__':
    input_file = '/home/sixigma/knowledge_map/chaos/conversations_part_05_of_05.json'
    output_file = '/home/sixigma/knowledge_map/extracted/part_05_extracted.json'

    process_conversations(input_file, output_file)
