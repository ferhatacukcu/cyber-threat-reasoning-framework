# modules/ai_signal_validator.py - AI Signal Validator (SADECE SİNYAL DOĞRULAMA)
import json
import re
from modules.ollama_client import OllamaClient

class AISignalValidator:
    """
    AI SADECE sinyal doğrulama yapar.
    - Attack classification'a karışmaz
    - Graph'a karışmaz
    - Reasoning'e karışmaz
    - Sadece signal.valid = True/False döndürür
    """
    
    def __init__(self, use_ai=True):
        self.use_ai = use_ai
        self.ollama = OllamaClient() if use_ai else None
        self.validated_signals = {}
    
    def validate_signal(self, signal_id: str, signal_value: str, context: str) -> dict:
        """Tek bir sinyali doğrula - AI ile"""
        if not self.use_ai or not self.ollama:
            return {"valid": True, "reason": "AI disabled", "confidence": 0.5}
        
        try:
            prompt = self._build_prompt(signal_id, signal_value, context)
            response = self.ollama.validate_entry(prompt)
            
            if response:
                result = self._parse_response(response)
                return {
                    "valid": result.get("valid", True),
                    "reason": result.get("reason", "unknown"),
                    "confidence": result.get("confidence", 0.5)
                }
            
        except Exception as e:
            print(f"    [AI] Hata: {e}")
        
        return {"valid": True, "reason": "AI error, keeping signal", "confidence": 0.5}
    
    def _build_prompt(self, signal_id: str, signal_value: str, context: str) -> str:
        """AI prompt'u - SADECE SİNYAL DOĞRULAMA"""
        return f"""Bir siber güvenlik sinyalini doğrula.

Sinyal ID: {signal_id}
Sinyal değeri: {signal_value[:100]}
Bağlam: {context[:200]}

Görevin:
1. Bu sinyal GERÇEK bir saldırı kanıtı mı?
2. Yoksa dokümantasyon, örnek, eğitim metni mi?

Sadece JSON formatında cevap ver:
{{"valid": true/false, "reason": "kısa açıklama", "confidence": 0.0-1.0}}

Kurallar:
- Gerçek exploit kanıtı ise -> valid: true
- Dokümantasyon/örnek/eğitim ise -> valid: false
- Emin değilsen -> valid: true (yanlış pozitiften kaçın)"""
    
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
        return {"valid": True, "reason": "parse error", "confidence": 0.5}
