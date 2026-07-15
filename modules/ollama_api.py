#!/usr/bin/env python3
# ollama_api.py - Ollama Native API ile hızlı inference

import requests
import json

class OllamaAPI:
    # MEVCUT MODELİ KULLAN
    def __init__(self, model="hf.co/AlicanKiraz0/Kizagan-E4B-Turkish-Reasoning-Model-Q8_0-GGUF:latest", base_url="http://localhost:11434"):
        self.model = model
        self.base_url = base_url
    
    def generate(self, prompt):
        url = f"{self.base_url}/api/generate"
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": 0.0,
                "num_predict": 200,
                "num_ctx": 4096
            }
        }
        
        try:
            response = requests.post(url, json=payload, timeout=60)
            response.raise_for_status()
            return response.json().get("response", "")
        except Exception as e:
            print(f"  [OLLAMA] Hata: {e}")
            return ""

if __name__ == "__main__":
    client = OllamaAPI()
    response = client.generate("SQL injection nedir? Kısa cevap ver.")
    print("Response:", response)
