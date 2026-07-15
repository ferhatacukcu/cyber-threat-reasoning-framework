# modules/ollama_client.py - Ollama API Client
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from ollama_api import OllamaAPI

class OllamaClient:
    def __init__(self, model="hf.co/AlicanKiraz0/Kizagan-E4B-Turkish-Reasoning-Model-Q8_0-GGUF:latest", base_url="http://localhost:11434"):
        self.api = OllamaAPI(model=model, base_url=base_url)
        self.model = model
    
    def enrich_signal(self, text, signal_id, mechanism):
        prompt = self._build_enrichment_prompt(text, signal_id, mechanism)
        response = self.api.generate(prompt)
        return response if response else self._get_fallback_description(signal_id)
    
    def generate_causal_graph(self, text, signal_ids):
        prompt = self._build_graph_prompt(text, signal_ids)
        response = self.api.generate(prompt)
        return self._parse_graph_response(response)
    
    def validate_entry(self, prompt: str) -> str:
        response = self.api.generate(prompt)
        return response if response else None
    
    def _build_enrichment_prompt(self, text, signal_id, mechanism):
        return f"""Verilen metindeki '{signal_id}' sinyalini analiz et.
        
Metin: {text[:300]}...

Sinyal: {signal_id}
Mekanizma: {mechanism}

Bu sinyal ne anlama geliyor? Kısa bir açıklama yap (max 50 kelime)."""
    
    def _build_graph_prompt(self, text, signal_ids):
        return f"""Verilen sinyaller arasındaki nedensel ilişkileri bul.
        
Metin: {text[:300]}...
Sinyaller: {signal_ids}

JSON formatında edge listesi döndür:
[{{"source": "sinyal1", "target": "sinyal2", "type": "causes"}}]"""
    
    def _parse_graph_response(self, response):
        import json
        import re
        try:
            return json.loads(response)
        except:
            json_match = re.search(r'\[.*\]', response, re.DOTALL)
            if json_match:
                try:
                    return json.loads(json_match.group())
                except:
                    pass
        return []
    
    def _get_fallback_description(self, signal_id):
        fallbacks = {
            'SQ_QUOTE': 'SQL sorgusunda string sonlandırma tespit edildi',
            'SQ_LOGIC': 'SQL mantıksal operatör kullanımı tespit edildi',
            'XS_TAG': 'HTML etiketi enjeksiyonu tespit edildi',
            'XS_PROTO': 'JavaScript protokolü kullanımı tespit edildi',
            'CI_PIPE': 'Komut zincirleme tespit edildi',
            'PT_DOTDOT': 'Path traversal tespit edildi',
            'JNDI_LOOKUP': 'JNDI lookup denemesi tespit edildi',
            'TRUST_BOUNDARY': 'Güven sınırı ihlali tespit edildi'
        }
        return fallbacks.get(signal_id, f'{signal_id} sinyali tespit edildi')
