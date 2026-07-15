# modules/ai_final_validator.py - AI Son Kontrol (SADECE CONFIRMED OLANLARI KORUR)
import json
import re
from modules.ollama_client import OllamaClient

class AIFinalValidator:
    """
    AI Son Kontrol - SADECE DOKÜMANTASYON OLANLARI TEMİZLER
    
    KURALLAR:
    1. Context Analyzer "confirmed" dediyse -> ASLA silme
    2. Context Analyzer "documentation" dediyse -> SİLEBİLİR
    3. Context Analyzer "attempt" dediyse -> SİLME (koru)
    4. AI sadece "documentation" olanları temizleyebilir
    """
    
    def __init__(self, use_ai=True):
        self.use_ai = use_ai
        self.ollama = OllamaClient() if use_ai else None
        self.fix_count = 0
        self.total_count = 0
        self.false_positives_removed = 0
    
    def validate(self, entry: dict) -> dict:
        """Entry'yi AI ile son kontrol et - CONFIRMED KORUNUR"""
        self.total_count += 1
        
        if not self.use_ai or not self.ollama:
            return entry
        
        try:
            print(f"    [AI] Son kontrol başlıyor (CONFIRMED KORUNUR)...")
            
            # 1. Mevcut sinyalleri ve context'lerini al
            signals_with_context = self._get_signals_with_context(entry)
            
            if not signals_with_context:
                print(f"    [AI] Sinyal yok, atlanıyor")
                return entry
            
            # 2. Sadece documentation olanları AI'ya sor
            documentation_signals = [
                s for s in signals_with_context 
                if s.get("context_type") == "documentation"
            ]
            
            if not documentation_signals:
                print(f"    [AI] Dokümantasyon sinyali yok, atlanıyor")
                entry["ai_validated"] = True
                return entry
            
            # 3. AI'ya sadece documentation sinyalleri sor
            prompt = self._build_prompt(documentation_signals)
            response = self.ollama.validate_entry(prompt)
            
            if response:
                ai_result = self._parse_response(response)
                fp_signals = ai_result.get("false_positives", [])
                
                # 4. SADECE documentation olanları sil
                to_remove = []
                for sig in documentation_signals:
                    if sig["id"] in fp_signals:
                        to_remove.append(sig["id"])
                
                if to_remove:
                    # Sadece documentation sinyallerini sil
                    entry = self._remove_from_graph(entry, to_remove)
                    entry["ai_validated"] = True
                    entry["ai_changes"] = ai_result.get("changes", [])
                    entry["ai_confidence"] = ai_result.get("confidence", 0.0)
                    entry["ai_removed_signals"] = to_remove
                    self.fix_count += 1
                    self.false_positives_removed += len(to_remove)
                    
                    print(f"    [AI] ✅ Dokümantasyon sinyalleri temizlendi: {to_remove}")
                    print(f"    [AI] ✅ Confirmed sinyaller KORUNDU")
                else:
                    entry["ai_validated"] = True
                    entry["ai_confidence"] = 1.0
                    print(f"    [AI] ✅ Son kontrol: OK (dokümantasyon sinyali yok)")
            else:
                print(f"    [AI] ⚠️ AI yanıt vermedi, mevcut durum korundu")
            
        except Exception as e:
            print(f"    [AI] ❌ Hata: {e}")
            print(f"    [AI] Mevcut durum korundu")
        
        return entry
    
    def _get_signals_with_context(self, entry: dict) -> list:
        """Sinyalleri ve context'lerini al"""
        signals = []
        
        # Graph nodes'dan al
        for node in entry.get("graph", {}).get("nodes", []):
            signal_id = node.get("id")
            # Context analizinden context tipini bul
            context_type = "unknown"
            
            # Context analysis'dan kontrol et
            for item in entry.get("context_analysis_detail", []):
                if item.get("signal_id") == signal_id:
                    context_type = item.get("context_type", "unknown")
                    break
            
            signals.append({
                "id": signal_id,
                "context_type": context_type,
                "evidence": node.get("evidence", [])
            })
        
        return signals
    
    def _build_prompt(self, documentation_signals: list) -> str:
        """AI prompt'u - SADECE DOKÜMANTASYON KONTROLÜ"""
        signal_list = "\n".join([
            f"  - {s['id']}: {s.get('evidence', [{}])[0].get('value', '')[:50]}"
            for s in documentation_signals
        ])
        
        return f"""Aşağıdaki sinyaller DOKÜMANTASYON örneği mi?

Sinyaller:
{signal_list}

Görevin:
1. Sadece GERÇEKTEN dokümantasyon/örnek/eğitim olanları işaretle.
2. Gerçek exploit kanıtı olanları ASLA işaretleme.

Kurallar:
- "örnek", "example", "tutorial", "readme" içeriyorsa -> false positive
- payload gönderildi, çalıştı, döndü gibi ifadeler varsa -> KORU

Sadece JSON formatında cevap ver:
{{"false_positives": ["sinyal_id1"], "changes": ["açıklama"], "confidence": 0.0-1.0}}"""
    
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
        return {"false_positives": [], "changes": [], "confidence": 0.0}
    
    def _remove_from_graph(self, entry: dict, to_remove: list) -> dict:
        """Sadece dokümantasyon sinyallerini kaldır"""
        if not to_remove:
            return entry
        
        # Nodes'dan kaldır
        if "graph" in entry and "nodes" in entry["graph"]:
            entry["graph"]["nodes"] = [
                n for n in entry["graph"]["nodes"]
                if n.get("id") not in to_remove
            ]
            entry["graph"]["total_nodes"] = len(entry["graph"]["nodes"])
        
        # Edges'den kaldır
        if "graph" in entry and "edges" in entry["graph"]:
            entry["graph"]["edges"] = [
                e for e in entry["graph"]["edges"]
                if e.get("source") not in to_remove and e.get("target") not in to_remove
            ]
            entry["graph"]["total_edges"] = len(entry["graph"]["edges"])
        
        # Causal chain'den kaldır
        if "graph" in entry and "causal_chain" in entry["graph"]:
            entry["graph"]["causal_chain"] = [
                c for c in entry["graph"]["causal_chain"]
                if c.get("from") not in to_remove and c.get("to") not in to_remove
            ]
        
        # Signals'dan kaldır
        if "signals" in entry:
            entry["signals"] = [
                s for s in entry["signals"]
                if s.get("id") not in to_remove
            ]
        
        return entry
    
    def get_stats(self):
        return {
            "total": self.total_count,
            "fixed": self.fix_count,
            "false_positives_removed": self.false_positives_removed,
            "fix_rate": self.fix_count / self.total_count if self.total_count > 0 else 0
        }
