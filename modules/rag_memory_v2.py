# modules/rag_memory_v2.py - Quality-based RAG (düşük eşik)

import json
import hashlib
import os
from collections import OrderedDict
from datetime import datetime

class RAGMemoryV2:
    def __init__(self, memory_path="logs/rag_memory_v2.json", max_size=200):
        self.memory_path = memory_path
        self.max_size = max_size
        self.memory = OrderedDict()
        self.permanent_memory = {}
        self.learning_stats = {"learned_count": 0, "last_learned": None}
        self.load()
    
    def load(self):
        os.makedirs(os.path.dirname(self.memory_path), exist_ok=True)
        if os.path.exists(self.memory_path):
            try:
                with open(self.memory_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    self.memory = OrderedDict(data.get("temporary", {}))
                    self.permanent_memory = data.get("permanent", {})
                    self.learning_stats = data.get("stats", {"learned_count": 0, "last_learned": None})
            except:
                pass
    
    def save(self):
        with open(self.memory_path, "w", encoding="utf-8") as f:
            json.dump({
                "temporary": dict(self.memory),
                "permanent": self.permanent_memory,
                "stats": self.learning_stats
            }, f, ensure_ascii=False, indent=2)
    
    def _get_key(self, text):
        return hashlib.sha256(text.encode()).hexdigest()[:16]
    
    def _extract_pattern(self, text):
        return text[:80]
    
    def recall(self, text):
        key = self._get_key(text)
        if key in self.permanent_memory:
            self.permanent_memory[key]["last_accessed"] = datetime.now().isoformat()
            self.save()
            return self.permanent_memory[key]["result"]
        if key in self.memory:
            self.memory[key]["access_count"] += 1
            self.memory[key]["last_accessed"] = datetime.now().isoformat()
            self.save()
            return self.memory[key]["result"]
        return None
    
    def remember(self, text, result, quality_score=0):
        key = self._get_key(text)
        if key in self.permanent_memory:
            return
        
        # YENİ EŞİKLER (DÜŞÜK): >=40 kalıcı, >=25 geçici
        if quality_score >= 40:
            memory_type = "permanent"
        elif quality_score >= 25:
            memory_type = "temporary"
        else:
            print(f"    [RAG] Kalite cok dusuk ({quality_score}), ogrenilmedi")
            return
        
        entry = {
            "result": result,
            "quality": quality_score,
            "memory_type": memory_type,
            "access_count": 0,
            "first_seen": datetime.now().isoformat(),
            "last_accessed": datetime.now().isoformat(),
            "text_preview": text[:100],
            "pattern": self._extract_pattern(text)
        }
        
        if memory_type == "permanent":
            self.permanent_memory[key] = entry
            self.learning_stats["learned_count"] += 1
            self.learning_stats["last_learned"] = datetime.now().isoformat()
            print(f"    [RAG] KALICI hafiza: ogrenildi (quality: {quality_score})")
        else:
            self.memory[key] = entry
            print(f"    [RAG] GECICI hafiza: kaydedildi (quality: {quality_score})")
        
        self.save()
    
    def get_stats(self):
        return {
            "temporary_size": len(self.memory),
            "permanent_size": len(self.permanent_memory),
            "learned_count": self.learning_stats["learned_count"],
            "last_learned": self.learning_stats["last_learned"],
            "memory_path": self.memory_path
        }
    
    def get_learned_patterns(self):
        return [{
            "pattern": v["pattern"],
            "quality": v["quality"],
            "memory_type": v["memory_type"],
            "first_seen": v["first_seen"]
        } for v in self.permanent_memory.values()]

if __name__ == "__main__":
    rag = RAGMemoryV2()
    rag.remember("test", {"result": "ok"}, quality_score=30)
    print(rag.get_stats())
