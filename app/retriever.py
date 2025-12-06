# app/retriever.py
from sentence_transformers import SentenceTransformer
import numpy as np
import faiss

EMBED_MODEL_NAME = "all-MiniLM-L6-v2"

class Retriever:
    def __init__(self):
        self.model = SentenceTransformer(EMBED_MODEL_NAME)
        self.corpus = []
        self.embeddings = None
        self.index = None

    def add_documents(self, docs):
        self.corpus.extend(docs)
        self._rebuild_index()

    def _rebuild_index(self):
        if not self.corpus:
            self.embeddings = None
            self.index = None
            return
        self.embeddings = self.model.encode(self.corpus, convert_to_numpy=True)
        dim = self.embeddings.shape[1]
        self.index = faiss.IndexFlatL2(dim)
        self.index.add(self.embeddings)

    def get_context_for_agent(self, agent_name, brief, k=3):
        if not self.index:
            return ""
        q_emb = self.model.encode([brief], convert_to_numpy=True)
        D, I = self.index.search(q_emb, k)
        docs = [self.corpus[i] for i in I[0] if i < len(self.corpus)]
        return " | ".join(docs)

    def embed_texts(self, texts):
        if not texts:
            return None
        return self.model.encode(texts, convert_to_numpy=True)

    def semantic_similarity(self, text_a, text_b):
        emb = self.model.encode([text_a, text_b], convert_to_numpy=True)
        # cosine similarity
        a, b = emb[0], emb[1]
        denom = (np.linalg.norm(a) * np.linalg.norm(b))
        if denom == 0:
            return 0.0
        return float(np.dot(a, b) / denom)
