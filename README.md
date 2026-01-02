# Knowledge Map Project

## Purpose

This project extracts and organizes valuable knowledge from personal GPT conversation history into a structured **Knowledge Map**. The goal is to build a personal knowledge base that captures insights, learnings, and discussions that have already occurred — not to generate new knowledge.

## Scope

### What to Include
- Profound, useful knowledge with lasting value
- Technical concepts and explanations
- Insights from discussions on complex topics
- Problem-solving approaches and solutions
- Domain-specific knowledge across multiple fields

### What to Exclude
- Daily casual chats
- Simple Q&A without depth
- Trivial exchanges
- Redundant or repetitive content

### Target Domains
- **Programming / Computer Science**: Languages, architectures, systems, tools
- **Economics / Politics**: Economic theory, political analysis
- **Investment / Stock Market**: Trading strategies, financial concepts
- **Health / Exercise**: Wellness, fitness, medical knowledge
- **Physics / Popular Science**: Scientific concepts, explanations
- **Philosophy**: Philosophical discussions, thought experiments
- **Military**: Military technology, strategy, history

## Source Data

- **Location**: `chaos/` directory
- **Format**: GPT conversation exports (JSON)
- **Files**:
  - `conversations.json` — Full history (~87MB)
  - `conversations_part_01-05_of_05.json` — Split into 5 parts for easier processing
- **Total**: 420 conversations

## User Preferences (Confirmed)

### Output Format
- **Primary**: Markdown files in folder structure
- **Secondary**: JSON format for structured data
- **Structure**: Single comprehensive guideline per topic when possible; separate files if needed for clarity
- **Principle**: Keep docs and logic smooth and interconnected

### Language
- **主要語言**: 中文
- **專業詞彙**: 可使用英文
- **說明文字**: 一兩句英文解釋也可以

### Depth of Extraction
- **NOT** just key concepts/summaries
- **Include**: Detailed explanations from GPT
- **Include**: Original questions for context (what was being asked and answered)
- **Goal**: Preserve the learning dialogue, not just the conclusions

### Processing Approach: Bottom-Up
- **DO NOT** use pre-defined topics to search content (top-down)
- **DO**: Read content first, then classify based on what's actually there
- Let taxonomy emerge organically from the conversations
- No domain prioritization — process all content equally

## Workflow

### Step 1: Content Extraction (Bottom-Up)
- Agents read through conversations
- Extract valuable knowledge pieces with context
- Identify what domain/topic each piece belongs to
- Flag uncertain items for user review

### Step 2: Organic Classification
- Group extracted knowledge by emergent themes
- Build taxonomy from the ground up
- Discover natural categories from the content itself

### Step 3: Knowledge Map Generation
- Create structured Markdown documents per domain
- Generate JSON index for structured access
- Build hierarchical organization: Domain → Topic → Knowledge Item
- Link related concepts across domains

### Step 4: Quality Verification
- Review agent outputs for accuracy
- Ensure content reflects actual discussions (not generated knowledge)
- Validate categorization and structure

## Guidelines

### Content Extraction Rules
1. **Faithfulness**: Only extract knowledge that was actually discussed
2. **Quality over Quantity**: Prefer fewer high-quality entries over many shallow ones
3. **Context Preservation**: Include original question + GPT explanation
4. **Language**: 主要中文，專業詞彙可用英文
5. **Bottom-Up**: Let categories emerge from content, don't force content into categories

### When Uncertain
- If unsure whether content is valuable enough, flag it for user review
- List ambiguous items with brief descriptions
- Let the user decide inclusion/exclusion

## Project Structure

```
knowledge_map/
├── README.md                 # This file
├── chaos/                    # Source data (GPT exports)
│   ├── conversations.json
│   └── conversations_part_*.json
└── [output structure TBD]    # Generated knowledge map
```

## Status

- [x] Project initialized
- [x] Source data available (420 conversations)
- [x] Bash permissions verified
- [x] User preferences confirmed (format, language, depth, bottom-up approach)
- [x] Content extraction completed (2,137 items extracted)
- [x] Organic classification complete (8 domains normalized)
- [x] Knowledge Map generated (1,902 markdown files)
- [ ] Quality verification complete

## Output Structure

```
knowledge_map/
├── INDEX.md                      # 主索引
├── 01_programming/               # 程式設計與電腦科學 (1,064 篇)
├── 02_economics_politics/        # 經濟與政治 (84 篇)
├── 03_investment/                # 投資與股市 (107 篇)
├── 04_health/                    # 健康與運動 (144 篇)
├── 05_science/                   # 物理與科普 (51 篇)
├── 06_philosophy/                # 哲學 (24 篇)
├── 07_military/                  # 軍事 (6 篇)
└── 08_general/                   # 一般知識 (422 篇)
```

## Extracted Data

```
extracted/
├── all_extracted.json            # 合併後的完整資料
├── categorized.json              # 分類後的資料
├── part_01-05_extracted.json     # 各分段萃取結果
```

---

*This knowledge map is a personal learning archive, built from conversations between the user and GPT.*
