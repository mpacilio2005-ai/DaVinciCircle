# app/moderator.py
import numpy as np
from sklearn.metrics.pairwise import cosine_distances

def compute_originality_scores(ideas, embeddings):
    if embeddings is None or len(ideas) == 0:
        return [0.0] * len(ideas)
    dist_matrix = cosine_distances(embeddings)
    n = dist_matrix.shape[0]
    scores = []
    for i in range(n):
        if n == 1:
            scores.append(0.0)
        else:
            avg = (np.sum(dist_matrix[i]) - dist_matrix[i, i]) / (n - 1)
            scores.append(float(avg))
    return scores

def compute_brand_fit_score_semantic(idea_text, retriever, brand_texts):
    """
    Use semantic similarity between idea and a short brand description corpus.
    brand_texts: list of strings representing brand values and claims
    returns average similarity 0..1
    """
    if not brand_texts:
        return 0.0
    sims = [retriever.semantic_similarity(idea_text, b) for b in brand_texts]
    # clamp negatives to 0
    sims = [max(0.0, s) for s in sims]
    return float(sum(sims) / len(sims))

def compute_brand_fit_score_keywords(idea_text, brand_keywords):
    text = idea_text.lower()
    hits = sum(1 for k in brand_keywords if k in text)
    return hits / max(1, len(brand_keywords))

def compute_brand_fit(idea_text, retriever, brand_keywords, brand_texts, alpha=0.6):
    # combine semantic and keyword approaches
    sem = compute_brand_fit_score_semantic(idea_text, retriever, brand_texts)
    kw = compute_brand_fit_score_keywords(idea_text, brand_keywords)
    return alpha * sem + (1 - alpha) * kw

def compute_feasibility_score(idea_text):
    length = len(idea_text)
    # concrete keywords increase feasibility
    concrete_terms = ["event", "spot", "app", "pop-up", "limited", "concerto", "contest", "gifting", "test drive", "installazione"]
    lower = idea_text.lower()
    bonus = sum(0.05 for t in concrete_terms if t in lower)
    score = max(0.0, 1.0 - (length / 400.0)) + bonus
    return min(1.0, score)

def deduplicate_semantic(contributions, retriever, threshold=0.85):
    """
    Remove semantically duplicate ideas.
    threshold: cosine similarity above which two ideas are considered duplicates (0..1)
    Keep the first occurrence.
    """
    unique = []
    seen_embs = []
    texts = [c["idea"] for c in contributions]
    embs = retriever.embed_texts(texts)
    if embs is None:
        return contributions
    for i, c in enumerate(contributions):
        e = embs[i]
        is_dup = False
        for se in seen_embs:
            # cosine similarity
            denom = (np.linalg.norm(e) * np.linalg.norm(se))
            if denom == 0:
                continue
            sim = float(np.dot(e, se) / denom)
            if sim >= threshold:
                is_dup = True
                break
        if not is_dup:
            unique.append(c)
            seen_embs.append(e)
    return unique

def aggregate_scores(originality, brand_fit, feasibility, weights=(0.5, 0.3, 0.2)):
    o, b, f = originality, brand_fit, feasibility
    w_o, w_b, w_f = weights
    # originality is a distance 0..2 roughly; normalize dividing by 1.0
    o_norm = min(1.0, o / 1.0)
    final = w_o * o_norm + w_b * b + w_f * f
    return round(float(final), 4)

def summarize_and_score(contributions, retriever, brand_keywords, brand_texts):
    # deduplicate semantically
    unique = deduplicate_semantic(contributions, retriever, threshold=0.88)

    texts = [c["idea"] for c in unique]
    embeddings = retriever.embed_texts(texts) if texts else None

    originality_scores = compute_originality_scores(unique, embeddings) if embeddings is not None else [0.0]*len(unique)
    results = []
    for i, c in enumerate(unique):
        o = originality_scores[i]
        b = compute_brand_fit(c["idea"], retriever, brand_keywords, brand_texts)
        f = compute_feasibility_score(c["idea"])
        final = aggregate_scores(o, b, f)
        results.append({**c, "originality": round(o,4), "brand_fit": round(b,4), "feasibility": round(f,4), "score": final})
    results.sort(key=lambda x: x["score"], reverse=True)
    return results

def pick_top(scored_list, k=3):
    return scored_list[:k]
