import numpy as np
from typing import List, Dict, Any
from sentence_transformers import SentenceTransformer

class Retriever:
    def __init__(self, indexer):
        self.indexer = indexer
        self.model = indexer.model
        self.index = indexer.index
        self.chunks = indexer.chunks

    def retrieve(self, query: str, k: int = 6) -> List[Dict[str, Any]]:
        """
        Retrieve top-k chunks for a query, then apply metadata-aware ranking.
        The final list is sorted by relevance (distance minus metadata boost),
        with active, customer‑facing, official documents ranked higher.
        """
        query_emb = self.model.encode([query], convert_to_numpy=True)
        distances, indices = self.index.search(query_emb.astype(np.float32), k)

        retrieved = []
        for idx in indices[0]:
            if idx < len(self.chunks):
                chunk = self.chunks[idx].copy()
                # Store the raw L2 distance as a score (lower is better)
                chunk["score"] = float(distances[0][list(indices[0]).index(idx)])
                retrieved.append(chunk)

        # Apply metadata ranking
        for chunk in retrieved:
            meta = chunk["metadata"]
            boost = 0.0

            # Boosts
            if meta.get("status") == "active":
                boost += 2.0
            if meta.get("audience") == "customer":
                boost += 0.5
            if meta.get("policy_authority") == "official":
                boost += 0.5

            # Penalties
            if meta.get("status") == "superseded":
                boost -= 3.0
            if meta.get("audience") == "internal":
                boost -= 2.0
            if meta.get("policy_authority") == "none":
                boost -= 2.0
            if meta.get("customer_answering") is False:
                boost -= 3.0

            # Lower boost means higher relevance_score (since score - boost)
            chunk["relevance_score"] = chunk["score"] - boost

        # Sort by relevance_score (ascending = better)
        retrieved.sort(key=lambda x: x["relevance_score"])
        return retrieved