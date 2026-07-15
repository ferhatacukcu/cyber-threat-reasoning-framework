# modules/context_analyzer.py - ZENGİN CONTEXT ANALYZER
import re
from typing import Dict, Any

class ContextAnalyzer:
    def __init__(self):
        self.context_keywords = {
            "confirmed": ["başarılı", "success", "döndü", "returned", "çalıştı", "executed", "okundu", "read"],
            "debug": ["debug", "hata", "error", "syntax", "OR", "ORDER BY", "column"],
            "runtime": ["çalıştı", "executed", "döndü", "returned", "başarılı", "success"],
            "documentation": ["örnek", "example", "sample", "eğitim", "training", "demo", "docs"],
            "attempt": ["denendi", "tried", "attempt", "gönderildi", "sent", "request"],
            "failed": ["başarısız", "failed", "çalışmadı", "did not work", "hata", "error"]
        }
    
    def analyze(self, text: str, signal_match: Dict[str, Any]) -> Dict[str, Any]:
        """Context analiz - zengin bağlam"""
        
        span = signal_match.get("span", (0, 0))
        start = max(0, span[0] - 200)
        end = min(len(text), span[1] + 200)
        context = text[start:end]
        
        # Context tiplerini puanla
        scores = {ctx: 0 for ctx in self.context_keywords.keys()}
        for ctx_type, keywords in self.context_keywords.items():
            for keyword in keywords:
                if re.search(keyword, context, re.IGNORECASE):
                    scores[ctx_type] += 1
        
        # En yüksek skorlu context tipi
        best_type = max(scores.items(), key=lambda x: x[1])
        
        if best_type[1] == 0:
            context_type = "unknown"
            confidence = 0.2
            is_documentation = False
            is_runtime = False
        elif best_type[0] == "documentation":
            context_type = "documentation"
            confidence = 0.0
            is_documentation = True
            is_runtime = False
        elif best_type[0] in ["confirmed", "runtime", "debug"]:
            context_type = "confirmed"
            confidence = min(0.95, 0.5 + (best_type[1] * 0.1))
            is_documentation = False
            is_runtime = True
        elif best_type[0] == "attempt":
            context_type = "attempted"
            confidence = 0.3
            is_documentation = False
            is_runtime = False
        else:
            context_type = "unknown"
            confidence = 0.2
            is_documentation = False
            is_runtime = False
        
        return {
            "signal_id": signal_match.get("id"),
            "value": signal_match.get("match"),
            "context_type": context_type,
            "confidence": confidence,
            "is_documentation": is_documentation,
            "is_runtime": is_runtime,
            "context_scores": scores
        }
