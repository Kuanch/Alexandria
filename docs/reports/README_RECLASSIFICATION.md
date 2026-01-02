# Knowledge Map Reclassification - Quick Reference

## Overview
This directory contains the results of a comprehensive review of the Programming & Computer Science domain in the knowledge map. Out of 1,106 items, 131 (11.8%) were identified as misclassified.

## Quick Stats

```
Total Items Analyzed:    1,106
Correctly Classified:      975 (88.2%)
Need Reclassification:     131 (11.8%)
```

## Files in This Analysis

### Main Output Files

1. **reclassify_programming.json** (63 KB)
   - Complete list of 131 misclassified items
   - Each item includes:
     - Item ID, title, original question
     - Current domain and suggested domain
     - Matched keywords
     - Confidence level (high/medium)

2. **RECLASSIFICATION_REPORT.md** (5.1 KB)
   - Detailed analysis report
   - Methodology explanation
   - Examples and recommendations

### Scripts

3. **reclassify_programming_articles.py** (7.2 KB)
   - Main classification script
   - Uses keyword matching with smart filtering
   - Can be rerun or modified for future use

4. **verify_reclassification.py**
   - Shows statistics and verification report
   - Displays confidence distribution

5. **show_domain_stats.py**
   - Shows overall domain distribution
   - Before/after comparison

6. **show_examples.py**
   - Shows example reclassifications by domain

## Quick Commands

### View the Summary
```bash
python3 /home/sixigma/knowledge_map/verify_reclassification.py
```

### View Domain Distribution
```bash
python3 /home/sixigma/knowledge_map/show_domain_stats.py
```

### View Examples by Category
```bash
python3 /home/sixigma/knowledge_map/show_examples.py
```

### Browse JSON Data
```bash
# View summary
cat /home/sixigma/knowledge_map/reclassify_programming.json | jq '.summary'

# View first 5 reclassifications
cat /home/sixigma/knowledge_map/reclassify_programming.json | jq '.reclassifications[0:5]'

# Count by domain
cat /home/sixigma/knowledge_map/reclassify_programming.json | jq '.summary.reclassification_by_domain'

# View high-confidence items only
cat /home/sixigma/knowledge_map/reclassify_programming.json | jq '.reclassifications[] | select(.confidence == "high")'
```

## Reclassification Targets

| Domain | Count | % of Misclassified |
|--------|-------|-------------------|
| 一般知識 (General) | 62 | 47.3% |
| 健康與運動 (Health) | 22 | 16.8% |
| 投資與股市 (Investment) | 18 | 13.7% |
| 經濟與政治 (Economics) | 16 | 12.2% |
| 軍事 (Military) | 9 | 6.9% |
| 哲學 (Philosophy) | 4 | 3.1% |

## Confidence Distribution

- **High Confidence**: 38 items (29.0%) - Can be applied directly
- **Medium Confidence**: 93 items (71.0%) - Should be manually reviewed

## Common Misclassification Patterns

### Health & Exercise
Articles about earthquakes causing dizziness, exercise routines, fasting, medical conditions
- Keywords: 頭暈, 健康, 運動, 醫, 病, 地震

### Investment & Stock Market
Articles about Fed rates, bond yields, stock trading, investment strategies
- Keywords: 利率, 股票, 投資, 公債, 聯準會

### General Knowledge
Automotive engineering, general science, daily life topics
- Often lacks clear domain keywords

### What Stayed in Programming
- Buildroot, QEMU, Linux kernel discussions
- ARM architecture, CPU/GPU architecture
- Docker, WSL, system programming
- ASIC/SoC technical design (not investment-focused)
- Database, networking, algorithms

## Next Steps

1. **Review High-Confidence Items** (38 items)
   - These can likely be applied directly

2. **Manually Review Medium-Confidence Items** (93 items)
   - Especially the "General Knowledge" category (62 items)
   - Automotive engineering topics may need a new category

3. **Apply Reclassifications**
   - Update the main categorized.json file
   - Move items to their correct domains

4. **Consider Domain Refinement**
   - Should automotive engineering have its own category?
   - Should hardware design (non-CS) be separated?

## Source Data

- **Input**: `/home/sixigma/knowledge_map/extracted/categorized.json`
- **Total Knowledge Items**: 2,137 across 8 domains
- **Programming Domain**: 51.8% of all items (1,106 items)

## Methodology

The classification uses:
1. **Keyword matching** for domain-specific terms
2. **Strong programming indicators** to prevent false negatives
3. **Multi-keyword matching** for higher confidence
4. **Context awareness** (title + question + explanation)

See `RECLASSIFICATION_REPORT.md` for detailed methodology.

---

**Last Updated**: 2025-12-31
**Analysis Tool**: reclassify_programming_articles.py
**Reviewer**: Automated keyword-based classification with manual review recommended
