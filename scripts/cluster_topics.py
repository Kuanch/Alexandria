#!/usr/bin/env python3
"""Cluster articles into topics using embeddings."""

import sys
from pathlib import Path
from collections import Counter, defaultdict
import re

# Add parent to path
sys.path.insert(0, str(Path(__file__).parent.parent))

import numpy as np
from sklearn.cluster import KMeans, AgglomerativeClustering
from sklearn.metrics import silhouette_score

from app.services.database import Database
from app.services.semantic_search import SemanticSearchService
from app.config import settings


def get_all_embeddings(semantic: SemanticSearchService) -> tuple[list, np.ndarray]:
    """Get all article IDs and their embeddings from ChromaDB."""
    collection = semantic.collection

    # Get all documents
    result = collection.get(include=["embeddings", "metadatas"])

    ids = result["ids"]
    embeddings = np.array(result["embeddings"])
    metadatas = result["metadatas"]

    return ids, embeddings, metadatas


def find_optimal_clusters(embeddings: np.ndarray, min_k: int = 10, max_k: int = 100) -> int:
    """Find optimal number of clusters using silhouette score."""
    print("Finding optimal number of clusters...")

    best_k = min_k
    best_score = -1

    # Sample for speed if too many points
    if len(embeddings) > 1000:
        sample_idx = np.random.choice(len(embeddings), 1000, replace=False)
        sample_embeddings = embeddings[sample_idx]
    else:
        sample_embeddings = embeddings

    for k in range(min_k, min(max_k, len(sample_embeddings) // 5), 10):
        kmeans = KMeans(n_clusters=k, random_state=42, n_init=3)
        labels = kmeans.fit_predict(sample_embeddings)
        score = silhouette_score(sample_embeddings, labels)
        print(f"  k={k}: silhouette={score:.4f}")

        if score > best_score:
            best_score = score
            best_k = k

    print(f"Optimal k={best_k} with silhouette={best_score:.4f}")
    return best_k


def extract_topic_name(articles: list[dict], max_words: int = 4) -> str:
    """Extract a representative topic name from a cluster of articles."""
    # Collect all summary titles and titles
    all_text = []
    for article in articles:
        if article.get("summary_title"):
            all_text.append(article["summary_title"])
        all_text.append(article.get("title", ""))

    combined = " ".join(all_text)

    # Extract key terms
    stop_words = {
        'the', 'a', 'an', 'is', 'are', 'was', 'were', 'be', 'been', 'have', 'has',
        'do', 'does', 'did', 'will', 'would', 'could', 'should', 'can', 'to', 'of',
        'in', 'for', 'on', 'with', 'at', 'by', 'from', 'as', 'and', 'or', 'but',
        'this', 'that', 'these', 'those', 'what', 'which', 'who', 'how', 'why',
        'guide', 'fixing', 'setup', 'comparing',
        'ai', 'ml', 'like', 'you', 'it', 'me', 'when', 'one', 'don', 'about',
        'http', 'https', 'www', 'com', 'search', 'entity', 'asset', 'content', 'type',
        '的', '是', '在', '了', '有', '和', '就', '不', '人', '都', '一', '這',
        '我', '你', '他', '她', '們', '個', '上', '來', '說', '為', '會', '那',
        '結論', '好的',
    }

    words = re.findall(r'[a-zA-Z]{2,}|[\u4e00-\u9fff]+', combined)
    word_counts = Counter(w.lower() for w in words if w.lower() not in stop_words)

    top_words = [word for word, _ in word_counts.most_common(max_words)]

    if not top_words:
        return "General Topic"

    # Format nicely
    formatted = []
    for word in top_words:
        if re.match(r'^[\u4e00-\u9fff]+$', word):
            formatted.append(word)
        elif word.upper() in ['API', 'SQL', 'CSS', 'HTML', 'JSON', 'HTTP', 'GPU', 'CPU', 'LLM', 'GPT', 'AI', 'ML', 'ETF', 'AWS', 'GCP', 'PDF']:
            formatted.append(word.upper())
        else:
            formatted.append(word.title())

    return " & ".join(formatted[:3]) if len(formatted) > 1 else formatted[0]


def cluster_by_category(
    ids: list,
    embeddings: np.ndarray,
    metadatas: list,
    db: Database,
    n_clusters_per_category: int = 15,
) -> dict:
    """Cluster articles within each category."""
    # Group by category
    category_data = defaultdict(lambda: {"ids": [], "embeddings": [], "indices": []})

    for i, (article_id, metadata) in enumerate(zip(ids, metadatas)):
        category = metadata.get("category", "08_general")
        category_data[category]["ids"].append(article_id)
        category_data[category]["embeddings"].append(embeddings[i])
        category_data[category]["indices"].append(i)

    all_topics = []
    article_topics = {}  # article_id -> topic_id

    for category, data in category_data.items():
        cat_ids = data["ids"]
        cat_embeddings = np.array(data["embeddings"])

        n_articles = len(cat_ids)
        if n_articles < 3:
            # Too few articles, make one topic
            n_clusters = 1
        else:
            # Scale clusters with category size
            n_clusters = min(n_clusters_per_category, n_articles // 3)
            n_clusters = max(2, n_clusters)

        print(f"\nClustering {category}: {n_articles} articles into ~{n_clusters} topics")

        if n_articles < 3:
            labels = [0] * n_articles
        else:
            kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=5)
            labels = kmeans.fit_predict(cat_embeddings)

        # Group articles by cluster
        clusters = defaultdict(list)
        for article_id, label in zip(cat_ids, labels):
            clusters[label].append(article_id)

        # Create topics for each cluster
        for cluster_id, article_ids in clusters.items():
            # Get full article data for naming
            articles = [db.get_article(aid) for aid in article_ids]
            articles = [a for a in articles if a]  # Filter None

            topic_name = extract_topic_name(articles)
            topic_id = f"topic_{category}_{cluster_id:03d}"

            topic = {
                "id": topic_id,
                "name": topic_name,
                "category": category,
                "article_count": len(article_ids),
                "description": f"Cluster of {len(article_ids)} related articles",
            }
            all_topics.append(topic)

            for aid in article_ids:
                article_topics[aid] = topic_id

            print(f"  Topic: {topic_name} ({len(article_ids)} articles)")

    return all_topics, article_topics


def main():
    """Cluster articles into topics."""
    import argparse

    parser = argparse.ArgumentParser(description='Cluster articles into topics')
    parser.add_argument('--clusters-per-category', type=int, default=15,
                        help='Target number of clusters per category')
    parser.add_argument('--dry-run', action='store_true',
                        help='Show what would be done without saving')
    args = parser.parse_args()

    db = Database()
    semantic = SemanticSearchService()

    # Check if embeddings exist
    count = semantic.get_count()
    if count == 0:
        print("No embeddings found. Run build_embeddings.py first.")
        return

    print(f"Found {count} article embeddings")

    # Get all embeddings
    print("Loading embeddings from ChromaDB...")
    ids, embeddings, metadatas = get_all_embeddings(semantic)
    print(f"Loaded {len(ids)} embeddings")

    # Cluster by category
    topics, article_topics = cluster_by_category(
        ids, embeddings, metadatas, db,
        n_clusters_per_category=args.clusters_per_category
    )

    print(f"\n=== Summary ===")
    print(f"Created {len(topics)} topics")
    print(f"Assigned {len(article_topics)} articles to topics")

    if args.dry_run:
        print("\n=== DRY RUN - No changes saved ===")
        return

    # Save topics to database
    print("\nSaving topics to database...")
    for topic in topics:
        db.insert_topic(topic)

    # Update article topic assignments
    print("Updating article topic assignments...")
    for article_id, topic_id in article_topics.items():
        db.update_article_topic(article_id, topic_id)

    print("Done!")


if __name__ == "__main__":
    main()
