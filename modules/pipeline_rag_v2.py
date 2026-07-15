# pipeline_rag_v2.py - RAG + Ensemble Pipeline

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from rag_memory_v2 import RAGMemoryV2
from hypothesis_tree import HypothesisTree
from pipeline import Pipeline

class RAGPipelineV2(Pipeline):
    def __init__(self, data_dir="data", min_quality_threshold=25, use_model=True):
        super().__init__(data_dir)
        self.rag = RAGMemoryV2()
        self.hypothesis_tree = HypothesisTree()
        self.min_quality_threshold = min_quality_threshold
        self.use_model = use_model
    
    def process_text(self, text, source_type="writeup"):
        cached = self.rag.recall(text)
        if cached:
            print(f"  [RAG] Hafizadan alindi")
            return cached["result"] if isinstance(cached, dict) and "result" in cached else cached
        
        entry = super().process_text(text, source_type)
        quality = entry.get("reasoning_score", 0)
        if quality >= self.min_quality_threshold:
            self.rag.remember(text, entry, quality_score=quality)
        else:
            print(f"  [RAG] Kalite dusuk ({quality}), ogrenilmedi")
        return entry

if __name__ == "__main__":
    p = RAGPipelineV2(use_model=True)
    test = ("' OR '1'='1 yazinca tum kullanicilar listelendi", "writeup")
    entry = p.process_text(test[0], test[1])
    print(f"Graph confidence: {entry.get('graph_confidence')}")
    print(f"RAG Stats: {p.rag.get_stats()}")
