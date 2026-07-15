#!/usr/bin/env python3
# test_rag_plugin.py - RAG + Plugin Pipeline

import sys
import os
sys.path.insert(0, 'modules')

from modules.pipeline_plugin import PluginPipeline
from modules.rag_memory_v2 import RAGMemoryV2

def test_rag():
    print("=" * 60)
    print("RAG + PLUGIN PIPELINE TEST")
    print("=" * 60)
    
    rag = RAGMemoryV2()
    pipeline = PluginPipeline()
    
    test_text = "admin' OR '1'='1' -- SQL injection test"
    
    print(f"\n[INPUT] {test_text}")
    
    # İlk işlem
    result = pipeline.process_text(test_text, "auto")
    if result:
        print(f"  Attack: {result.get('attack_class', 'Unknown')}")
        print(f"  Signals: {result.get('signals', [])}")
        
        # RAG'a kaydet
        rag.remember(test_text, result, quality_score=55)
        
        # RAG'dan hatırla
        cached = rag.recall(test_text)
        if cached:
            print(f"\n[RAG] Hafızadan alındı!")
            print(f"  Attack: {cached.get('attack_class', 'Unknown')}")
    
    print(f"\n[RAG Stats] {rag.get_stats()}")

if __name__ == "__main__":
    test_rag()
