# modules/ai_review.py - AI Review (DOĞRU KAYNAK)
import json
import re
from modules.ollama_client import OllamaClient

class AIReview:
    def __init__(self, use_ai=True):
        self.use_ai = use_ai
        self.ollama = OllamaClient() if use_ai else None
        self.review_count = 0
    
    def _normalize_confidence(self, value) -> float:
        if isinstance(value, (int, float)):
            if value > 1:
                return min(1.0, value / 100)
            return max(0.0, min(1.0, value))
        if isinstance(value, str):
            if "%" in value:
                try:
                    return float(value.replace("%", "").strip()) / 100
                except:
                    pass
            try:
                num = float(value)
                if num > 1:
                    return min(1.0, num / 100)
                return max(0.0, min(1.0, num))
            except:
                pass
            if value.lower() in ["high", "yüksek"]:
                return 0.9
            if value.lower() in ["medium", "orta"]:
                return 0.6
            if value.lower() in ["low", "düşük"]:
                return 0.3
        return 0.5
    
    def review(self, entry: dict) -> dict:
        self.review_count += 1
        
        if not self.use_ai or not self.ollama:
            entry["ai_reviewed"] = False
            entry["ai_confidence"] = 0.0
            return entry
        
        try:
            print(f"    [AI] Review başlıyor...")
            
            # DOĞRU KAYNAKTAN OKU
            primary = entry.get("primary_attack", "Unknown")
            primary_conf = entry.get("primary_confidence", 0.0)
            validation = entry.get("validation_results", {})
            validation_status = "unknown"
            
            if primary in validation:
                validation_status = validation[primary].get("status", "unknown")
            
            prompt = f"""Bir siber güvenlik analiz sonucunu review et.

Primary Attack: {primary}
Primary Confidence: {primary_conf:.2f}
Validation Status: {validation_status}
Attack Classes: {entry.get('attack_classes', [])}
Graph Nodes: {len(entry.get('graph', {}).get('nodes', []))}
Graph Edges: {len(entry.get('graph', {}).get('edges', []))}

JSON formatında cevap ver:
{{"confidence": 0.85, "warnings": [], "recommendations": [], "explanation": ""}}"""
            
            response = self.ollama.validate_entry(prompt)
            
            if response:
                ai_result = self._parse_response(response)
                entry["ai_reviewed"] = True
                entry["ai_confidence"] = self._normalize_confidence(ai_result.get("confidence", 0.7))
                entry["ai_warnings"] = ai_result.get("warnings", [])
                entry["ai_recommendations"] = ai_result.get("recommendations", [])
                entry["ai_explanation"] = ai_result.get("explanation", "")
                
                print(f"    [AI] ✅ Review tamamlandı (AI confidence: {entry['ai_confidence']:.2f})")
            else:
                entry["ai_reviewed"] = False
                entry["ai_confidence"] = 0.0
                print(f"    [AI] ⚠️ AI yanıt vermedi")
            
        except Exception as e:
            print(f"    [AI] ❌ Hata: {e}")
            entry["ai_reviewed"] = False
            entry["ai_confidence"] = 0.0
        
        return entry
    
    def _parse_response(self, response: str) -> dict:
        try:
            return json.loads(response)
        except:
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
            if json_match:
                try:
                    return json.loads(json_match.group())
                except:
                    pass
        return {"confidence": 0.5, "warnings": [], "recommendations": [], "explanation": ""}
    
    def get_stats(self):
        return {"review_count": self.review_count, "use_ai": self.use_ai}
