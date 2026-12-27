"""TF-IDF cosine similarity for advisory duplicate-issue suggestions."""
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def find_similar_issues(target, candidates, *, threshold: float = 0.15, limit: int = 5):
    """Return the highest-scoring candidate issues; never merge or modify records."""
    candidates = [item for item in candidates if item.id != target.id]
    if not candidates:
        return []
    texts = [f"{target.title} {target.description}"] + [
        f"{item.title} {item.description}" for item in candidates
    ]
    matrix = TfidfVectorizer(ngram_range=(1, 2), stop_words="english").fit_transform(texts)
    scores = cosine_similarity(matrix[0:1], matrix[1:]).ravel()
    matches = []
    for issue, score in zip(candidates, scores):
        score = float(score)
        if score >= threshold:
            matches.append({
                "issue_id": issue.id,
                "title": issue.title,
                "status": issue.status,
                "similarity": score,
            })
    matches.sort(key=lambda item: item["similarity"], reverse=True)
    return matches[:limit]
