# Knowledge Map Feature Brainstorm

## Current State
- **2,137 articles** across 8 categories (Programming: 764, General: 954, Health: 154, Investment: 118, Economics: 93, Philosophy: 24, Science: 22, Military: 8)
- Features: Search (keyword + semantic), conversation grouping, expandable articles, bubble map visualization, date filtering

## User's Core Problem
The system feels like "just a database" - need features to make scattered knowledge more useful and connected.

## Understanding the Knowledge Journey

User identified a progression:
```
Recall → Review → Discover → Track Progress
```

Key insight: If **Review/Summary** is high quality, Discover and Track Progress become easier.

---

## Pain Points Identified

### Primary Issues (1 + 3):
1. **Too many results** - "I get 50 hits but can't find THE one I remember"
3. **Fragmented answers** - "The answer I need is split across multiple Q&As"

### Secondary Issue (4):
4. **No context** - "I find it but forget WHY I asked this or what led to it"

---

## LLM Integration Approaches (Pending Decision)

### Option 1: On-demand Only
- User clicks button, LLM summarizes/synthesizes
- **Pros**: Lower cost, control when AI runs, always fresh
- **Cons**: Wait time on each request

### Option 2: Pre-computed Summaries
- Batch jobs generate summaries, stored in DB
- **Pros**: Fast retrieval, no wait
- **Cons**: Higher upfront cost, summaries may get stale

### Option 3: Hybrid (Recommended)
- Pre-compute: Topic summaries, conversation summaries
- On-demand: Search synthesis, cross-topic connections
- **Pros**: Best balance of speed and freshness
- **Cons**: More complexity

**Open question**: Which LLM API? (Claude, OpenAI, local models)

---

## Feature Ideas

### Tier 1: Improve Recall

#### 1.1 Smart Search Results
- LLM-powered result ranking: "Here's the most relevant one and why"
- Show confidence scores and match explanations
- "Did you mean..." suggestions for ambiguous queries

#### 1.2 Search Synthesis
- When query matches multiple articles, synthesize into one coherent answer
- Show sources: "This answer combines insights from 3 conversations"
- Highlight which parts come from which source

### Tier 2: Enable Review

#### 2.1 Conversation Summaries
- Auto-generate 2-3 sentence summary for each conversation
- Store in DB, show in search results and conversation view
- Regenerate button if content updated

#### 2.2 Topic Summaries
- Aggregate summaries across conversations in same topic/category
- "Your knowledge about Python async: [summary of 15 Q&As]"
- Update weekly or on-demand

#### 2.3 Knowledge Cards
- Distill each Q&A into a "flashcard" format
- Key takeaway, main concept, when to use
- Good for quick review

### Tier 3: Support Discovery

#### 3.1 Connection Insights
- "These 3 topics are related because..."
- Surface unexpected connections across categories
- "You asked about X in programming and Y in economics - they share concept Z"

#### 3.2 Knowledge Gaps
- Identify topics you've touched but not deeply explored
- "You asked 5 questions about Docker but none about Docker networking"
- Suggest areas to explore

#### 3.3 Learning Paths
- Auto-generate suggested reading order for a topic
- "To understand X, read these 5 Q&As in this order"
- Based on concept dependencies

### Tier 4: Track Progress

#### 4.1 Timeline View
- Visual timeline of what you learned when
- Filter by category, show density over time
- "Last month you focused on Investment topics"

#### 4.2 Knowledge Evolution
- Track how your understanding changed
- "Your questions about X evolved from basic to advanced"
- Show progression within topics

#### 4.3 Weekly/Monthly Digest
- Auto-generated summary of recent learning
- Key topics, new connections discovered
- Email or in-app notification

---

## Additional Thoughts

### Quick Wins (No LLM needed)
1. **Better result previews** - Show more context in search results
2. **Related searches** - "People who searched X also searched Y" (based on your history)
3. **Bookmarks/Favorites** - Mark important Q&As for quick access
4. **Tags** - User-defined tags beyond categories

### Architecture Considerations
1. **Caching strategy** - Cache LLM responses with TTL
2. **Background processing** - Queue system for batch summarization
3. **Cost tracking** - Monitor API usage and costs
4. **Fallback** - Graceful degradation if LLM unavailable

### Data Model Additions
```
articles:
  + summary TEXT           -- AI-generated summary
  + summary_updated_at     -- When summary was generated
  + key_concepts TEXT[]    -- Extracted concepts/tags

topics:
  + topic_summary TEXT     -- Aggregated summary
  + article_ids TEXT[]     -- Articles in this topic

search_sessions:
  + query TEXT
  + results_shown TEXT[]
  + result_clicked TEXT    -- For learning relevance
```

---

## Next Steps

1. **Decide on LLM approach** (on-demand vs pre-computed vs hybrid)
2. **Choose LLM provider** (Claude API, OpenAI, local)
3. **Prioritize features** - Which tier to implement first?
4. **Design data model changes**
5. **Build incrementally** - Start with one feature, validate, expand

---

*Brainstorm session: 2026-01-04*
