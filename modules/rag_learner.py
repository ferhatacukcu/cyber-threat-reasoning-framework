# modules/rag_learner.py - Active RAG Learner
import json
import os
import hashlib
from datetime import datetime
from typing import Dict, Any, List, Optional

class RAGLearner:
    def __init__(self, memory_path="logs/rag_memory_v2.json"):
        self.memory_path = memory_path
        self.memory = self._load_memory()
    
    def _load_memory(self) -> Dict:
        if os.path.exists(self.memory_path):
            with open(self.memory_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {
            "patterns": {},
            "learned_signals": {},
            "learned_fp": {},
            "learned_chains": {},
            "stats": {
                "total_learned": 0,
                "last_learning": None
            }
        }
    
    def learn(self, entry: Dict[str, Any]) -> Dict[str, Any]:
        """Yeni pattern'leri öğren"""
        changes = []
        
        # 1. Yeni sinyal pattern'leri
        signals = entry.get("signals", [])
        for signal in signals:
            if signal not in self.memory["learned_signals"]:
                self.memory["learned_signals"][signal] = {
                    "first_seen": datetime.now().isoformat(),
                    "count": 1,
                    "contexts": []
                }
                changes.append(f"New signal: {signal}")
            else:
                self.memory["learned_signals"][signal]["count"] += 1
        
        # 2. Yeni FP pattern'leri
        fp_list = entry.get("false_positives", [])
        for fp in fp_list:
            if fp not in self.memory["learned_fp"]:
                self.memory["learned_fp"][fp] = {
                    "first_seen": datetime.now().isoformat(),
                    "count": 1,
                    "reason": entry.get("fp_reason", "unknown")
                }
                changes.append(f"New FP pattern: {fp}")
            else:
                self.memory["learned_fp"][fp]["count"] += 1
        
        # 3. Yeni attack chain
        causal_chain = entry.get("graph", {}).get("causal_chain", [])
        if causal_chain:
            chain_key = self._chain_key(causal_chain)
            if chain_key not in self.memory["learned_chains"]:
                self.memory["learned_chains"][chain_key] = {
                    "chain": causal_chain,
                    "first_seen": datetime.now().isoformat(),
                    "count": 1,
                    "confidence": entry.get("primary_confidence", 0.5)
                }
                changes.append(f"New attack chain: {len(causal_chain)} steps")
            else:
                self.memory["learned_chains"][chain_key]["count"] += 1
        
        # 4. Stats güncelle
        self.memory["stats"]["total_learned"] += len(changes)
        self.memory["stats"]["last_learning"] = datetime.now().isoformat()
        
        self._save_memory()
        
        return {
            "learned": len(changes) > 0,
            "changes": changes,
            "total_learned": self.memory["stats"]["total_learned"]
        }
    
    def recall(self, entry: Dict[str, Any]) -> Optional[Dict]:
        """Öğrenilen pattern'leri hatırla"""
        signals = entry.get("signals", [])
        
        # Benzer sinyal var mı?
        for signal in signals:
            if signal in self.memory["learned_signals"]:
                return {
                    "matched": signal,
                    "info": self.memory["learned_signals"][signal],
                    "type": "signal"
                }
        
        # Benzer FP var mı?
        fp_list = entry.get("false_positives", [])
        for fp in fp_list:
            if fp in self.memory["learned_fp"]:
                return {
                    "matched": fp,
                    "info": self.memory["learned_fp"][fp],
                    "type": "false_positive"
                }
        
        # Benzer chain var mı?
        causal_chain = entry.get("graph", {}).get("causal_chain", [])
        if causal_chain:
            chain_key = self._chain_key(causal_chain)
            if chain_key in self.memory["learned_chains"]:
                return {
                    "matched": "causal_chain",
                    "info": self.memory["learned_chains"][chain_key],
                    "type": "chain"
                }
        
        return None
    
    def _chain_key(self, chain: List[Dict]) -> str:
        """Chain için unique key oluştur"""
        steps = [f"{step.get('from', '')}->{step.get('to', '')}" for step in chain]
        return hashlib.sha256("|".join(steps).encode()).hexdigest()[:16]
    
    def _save_memory(self):
        os.makedirs(os.path.dirname(self.memory_path), exist_ok=True)
        with open(self.memory_path, 'w', encoding='utf-8') as f:
            json.dump(self.memory, f, ensure_ascii=False, indent=2)
    
    def get_stats(self) -> Dict:
        return {
            "learned_signals": len(self.memory["learned_signals"]),
            "learned_fp": len(self.memory["learned_fp"]),
            "learned_chains": len(self.memory["learned_chains"]),
            "total_learned": self.memory["stats"]["total_learned"],
            "last_learning": self.memory["stats"]["last_learning"]
        }
