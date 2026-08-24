import os
import pickle
import numpy as np
from pathlib import Path
from typing import List, Dict, Any
from sentence_transformers import SentenceTransformer
import faiss

from src.rag.parser import parse_markdown_file

class Indexer:
    def __init__(self, model_name="all-MiniLM-L6-v2"):
        self.model = SentenceTransformer(model_name)
        self.chunks = []
        self.index = None
        self.dimension = None

    def build_index(self, knowledge_base_dir: Path, derived_dir: Path):
        """Parse all markdown files, create embeddings, and build FAISS index."""
        all_chunks = []
        for md_file in knowledge_base_dir.glob("*.md"):
            chunks = parse_markdown_file(md_file)
            all_chunks.extend(chunks)
        
        self.chunks = all_chunks
        texts = [c["text"] for c in all_chunks]
        embeddings = self.model.encode(texts, convert_to_numpy=True)
        self.dimension = embeddings.shape[1]
        
        # Build FAISS index (L2)
        index = faiss.IndexFlatL2(self.dimension)
        index.add(embeddings.astype(np.float32))
        self.index = index
        
        # Save index and chunks to derived_data
        derived_dir.mkdir(parents=True, exist_ok=True)
        faiss.write_index(index, str(derived_dir / "faiss.index"))
        with open(derived_dir / "chunks.pkl", "wb") as f:
            pickle.dump(all_chunks, f)
    
    def load_index(self, derived_dir: Path):
        """Load pre-built index and chunks."""
        self.index = faiss.read_index(str(derived_dir / "faiss.index"))
        with open(derived_dir / "chunks.pkl", "rb") as f:
            self.chunks = pickle.load(f)
        self.dimension = self.index.d