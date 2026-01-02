#!/usr/bin/env python3
"""
Knowledge Extraction Script for conversations_part_04_of_05.json
Extracts valuable knowledge from GPT conversation exports.
"""

import json
from datetime import datetime
from typing import List, Dict, Any, Optional

class KnowledgeExtractor:
    def __init__(self, source_file: str, output_file: str):
        self.source_file = source_file
        self.output_file = output_file
        self.knowledge_items = []
        self.skipped_conversations = []
        self.uncertain_items = []
        self.total_conversations = 0
        self.item_counter = 1

    def extract_messages_from_mapping(self, mapping: Dict) -> List[Dict[str, str]]:
        """Extract messages from the conversation mapping structure."""
        messages = []

        for node_id, node_data in mapping.items():
            if not node_data or 'message' not in node_data:
                continue

            message = node_data.get('message')
            if not message:
                continue

            author_role = message.get('author', {}).get('role')
            content = message.get('content', {})

            if not author_role or not content:
                continue

            # Extract text content
            parts = content.get('parts', [])
            if not parts:
                continue

            text_content = ""
            for part in parts:
                if isinstance(part, str):
                    text_content += part + "\n"
                elif isinstance(part, dict):
                    # Handle complex content types if needed
                    pass

            if text_content.strip():
                messages.append({
                    'role': author_role,
                    'content': text_content.strip()
                })

        return messages

    def is_valuable_conversation(self, messages: List[Dict]) -> tuple[bool, str]:
        """Determine if a conversation contains valuable knowledge."""
        if len(messages) < 2:
            return False, "too short"

        # Calculate total content length
        total_length = sum(len(msg['content']) for msg in messages)

        # Skip very short conversations
        if total_length < 150:
            return False, "trivial/too short"

        # Look for keywords indicating valuable content
        valuable_keywords = [
            # Technical
            'algorithm', 'programming', 'code', 'system', 'architecture', 'design pattern',
            'database', 'network', 'security', 'performance', 'optimization',
            # Investment/Economics
            'investment', 'market', 'economic', 'finance', 'trading', 'portfolio',
            'dividend', 'valuation', 'risk', 'return',
            # Health/Science
            'health', 'exercise', 'nutrition', 'biology', 'chemistry', 'physics',
            'medical', 'scientific', 'research',
            # Philosophy/Strategy
            'philosophy', 'strategy', 'military', 'tactical', 'theory',
            # Chinese equivalents
            '演算法', '程式', '系統', '架構', '設計模式', '資料庫', '網路', '安全',
            '投資', '市場', '經濟', '金融', '交易', '投資組合', '風險', '報酬',
            '健康', '運動', '營養', '生物', '化學', '物理', '醫學', '科學', '研究',
            '哲學', '策略', '軍事', '戰術', '理論'
        ]

        # Keywords indicating trivial content
        trivial_keywords = [
            'thank you', 'thanks', 'hello', 'hi', 'bye', 'goodbye',
            '謝謝', '你好', '再見', 'translate', '翻譯'
        ]

        content_lower = ' '.join(msg['content'] for msg in messages).lower()

        # Check for trivial patterns
        for keyword in trivial_keywords:
            if keyword in content_lower and total_length < 500:
                return False, "trivial chat"

        # Check for valuable patterns
        for keyword in valuable_keywords:
            if keyword in content_lower:
                return True, ""

        # If longer conversation without clear keywords, it might still be valuable
        if total_length > 1000:
            return True, ""

        return False, "unclear value"

    def extract_knowledge_from_conversation(self, conv: Dict) -> Optional[Dict]:
        """Extract knowledge from a single conversation."""
        mapping = conv.get('mapping', {})
        if not mapping:
            return None

        messages = self.extract_messages_from_mapping(mapping)
        is_valuable, skip_reason = self.is_valuable_conversation(messages)

        conv_title = conv.get('title', 'Untitled')

        if not is_valuable:
            self.skipped_conversations.append({
                'title': conv_title,
                'reason': skip_reason
            })
            return None

        # Extract user question and assistant response
        user_message = ""
        assistant_message = ""

        for msg in messages:
            if msg['role'] == 'user' and not user_message:
                user_message = msg['content']
            elif msg['role'] == 'assistant' and not assistant_message:
                assistant_message = msg['content']

            # If we found both, we can stop
            if user_message and assistant_message:
                break

        if not user_message or not assistant_message:
            self.skipped_conversations.append({
                'title': conv_title,
                'reason': 'no clear Q&A pattern'
            })
            return None

        # Determine confidence based on content quality
        confidence = self.determine_confidence(user_message, assistant_message)

        # Suggest domain and topics
        domain, topics = self.suggest_categorization(user_message, assistant_message)

        knowledge_item = {
            'id': f"p4_{self.item_counter:03d}",
            'title': conv_title[:100],  # Limit title length
            'original_question': user_message[:1000],  # Limit length
            'explanation': assistant_message[:5000],  # Limit length
            'suggested_domain': domain,
            'suggested_topics': topics,
            'source_conversation': {
                'title': conv_title,
                'conversation_id': conv.get('id', 'unknown'),
                'create_time': conv.get('create_time', 0)
            },
            'confidence': confidence
        }

        self.item_counter += 1

        if confidence == 'uncertain':
            self.uncertain_items.append({
                'title': conv_title,
                'brief_description': user_message[:200],
                'reason_for_uncertainty': 'Automated classification uncertain'
            })

        return knowledge_item

    def determine_confidence(self, question: str, answer: str) -> str:
        """Determine confidence level of knowledge extraction."""
        total_length = len(question) + len(answer)

        # High confidence: detailed technical/substantive content
        high_confidence_keywords = [
            'algorithm', 'implementation', 'explanation', 'principle', 'theory',
            'concept', 'mechanism', 'process', 'analysis', 'architecture',
            '演算法', '實作', '解釋', '原理', '理論', '概念', '機制', '過程', '分析', '架構'
        ]

        content_lower = (question + " " + answer).lower()

        if total_length > 2000:
            for keyword in high_confidence_keywords:
                if keyword in content_lower:
                    return 'high'

        if total_length > 800:
            return 'medium'

        return 'uncertain'

    def suggest_categorization(self, question: str, answer: str) -> tuple[str, List[str]]:
        """Suggest domain and topics for the knowledge item."""
        content = (question + " " + answer).lower()

        # Domain mapping
        domain_keywords = {
            'Computer Science & Programming': [
                'algorithm', 'programming', 'code', 'software', 'debug', 'compile',
                'python', 'javascript', 'java', 'c++', 'database', 'sql',
                '程式', '演算法', '軟體', '編譯', '除錯'
            ],
            'Investment & Economics': [
                'investment', 'stock', 'bond', 'market', 'trading', 'portfolio',
                'dividend', 'valuation', 'economic', 'finance',
                '投資', '股票', '債券', '市場', '交易', '金融', '經濟'
            ],
            'Health & Exercise': [
                'health', 'exercise', 'fitness', 'nutrition', 'diet', 'workout',
                'muscle', 'cardio', 'training',
                '健康', '運動', '營養', '飲食', '訓練', '肌肉'
            ],
            'Science & Engineering': [
                'physics', 'chemistry', 'biology', 'engineering', 'scientific',
                'research', 'experiment', 'theory',
                '物理', '化學', '生物', '工程', '科學', '研究', '實驗'
            ],
            'Philosophy & Strategy': [
                'philosophy', 'strategy', 'military', 'tactical', 'logic',
                'reasoning', 'ethics', 'moral',
                '哲學', '策略', '軍事', '戰術', '邏輯', '推理', '倫理'
            ],
            'Mathematics': [
                'mathematics', 'calculus', 'algebra', 'geometry', 'statistics',
                'probability', 'equation', 'proof',
                '數學', '微積分', '代數', '幾何', '統計', '機率', '方程式', '證明'
            ]
        }

        # Find matching domain
        domain = 'General Knowledge'
        max_matches = 0

        for domain_name, keywords in domain_keywords.items():
            matches = sum(1 for keyword in keywords if keyword in content)
            if matches > max_matches:
                max_matches = matches
                domain = domain_name

        # Extract topics (simple keyword extraction)
        topics = []
        all_topic_keywords = [
            'algorithm', 'data structure', 'system design', 'database', 'network',
            'security', 'optimization', 'programming', 'web development',
            'investment strategy', 'market analysis', 'risk management', 'portfolio',
            'exercise', 'nutrition', 'health', 'fitness',
            'physics', 'chemistry', 'biology', 'engineering',
            'philosophy', 'logic', 'strategy', 'ethics',
            'mathematics', 'statistics', 'probability',
            '演算法', '資料結構', '系統設計', '資料庫', '網路', '安全', '優化',
            '投資策略', '市場分析', '風險管理', '投資組合',
            '運動', '營養', '健康', '數學', '統計', '機率', '哲學', '邏輯', '策略'
        ]

        for topic in all_topic_keywords:
            if topic in content:
                topics.append(topic)
                if len(topics) >= 5:  # Limit to 5 topics
                    break

        if not topics:
            topics = ['general']

        return domain, topics

    def process(self):
        """Main processing function."""
        print(f"Loading conversations from {self.source_file}...")

        with open(self.source_file, 'r', encoding='utf-8') as f:
            conversations = json.load(f)

        self.total_conversations = len(conversations)
        print(f"Total conversations to process: {self.total_conversations}")

        for i, conv in enumerate(conversations, 1):
            if i % 10 == 0:
                print(f"Processing conversation {i}/{self.total_conversations}...")

            knowledge_item = self.extract_knowledge_from_conversation(conv)
            if knowledge_item:
                self.knowledge_items.append(knowledge_item)

        # Create output structure
        output = {
            'extraction_metadata': {
                'source_file': 'conversations_part_04_of_05.json',
                'extraction_date': datetime.now().strftime('%Y-%m-%d'),
                'total_conversations_processed': self.total_conversations,
                'knowledge_items_extracted': len(self.knowledge_items)
            },
            'knowledge_items': self.knowledge_items,
            'skipped_conversations': self.skipped_conversations[:100],  # Limit for file size
            'uncertain_items': self.uncertain_items
        }

        # Write output
        print(f"\nWriting output to {self.output_file}...")
        with open(self.output_file, 'w', encoding='utf-8') as f:
            json.dump(output, f, ensure_ascii=False, indent=2)

        # Print summary
        print("\n" + "="*80)
        print("EXTRACTION SUMMARY")
        print("="*80)
        print(f"Total conversations processed: {self.total_conversations}")
        print(f"Knowledge items extracted: {len(self.knowledge_items)}")
        print(f"Conversations skipped: {len(self.skipped_conversations)}")
        print(f"Uncertain items flagged: {len(self.uncertain_items)}")
        print(f"\nOutput written to: {self.output_file}")
        print("="*80)

def main():
    source_file = '/home/sixigma/knowledge_map/chaos/conversations_part_04_of_05.json'
    output_file = '/home/sixigma/knowledge_map/extracted/part_04_extracted.json'

    extractor = KnowledgeExtractor(source_file, output_file)
    extractor.process()

if __name__ == '__main__':
    main()
