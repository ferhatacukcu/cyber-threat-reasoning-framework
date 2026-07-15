# modules/signal_extractor.py - Signal Extractor
import json
import os
import re

class SignalExtractor:
    def __init__(self, data_dir="data"):
        self.data_dir = data_dir
        self.signals = []
        self._load_library()
    
    def _load_library(self):
        library_path = os.path.join(self.data_dir, "signal_library.json")
        if os.path.exists(library_path):
            try:
                with open(library_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    # Hem eski hem yeni formatı destekle
                    if isinstance(data, list):
                        self.signals = data
                    elif isinstance(data, dict) and "signals" in data:
                        self.signals = data["signals"]
                    else:
                        self.signals = data
            except Exception as e:
                print(f"  [ERROR] signal_library.json yüklenemedi: {e}")
                self.signals = []
    
    def extract(self, text):
        """Text'ten sinyal çıkar"""
        results = []
        for signal_def in self.signals:
            signal_id = signal_def.get("id")
            regex = signal_def.get("regex", "")
            weight = signal_def.get("weight", 0.5)
            mechanism_affinity = signal_def.get("mechanism_affinity", [])
            attack_affinity = signal_def.get("attack_affinity", [])
            
            try:
                matches = re.finditer(regex, text, re.IGNORECASE | re.DOTALL)
                for match in matches:
                    results.append({
                        "id": signal_id,
                        "regex": regex,
                        "weight": weight,
                        "mechanism": mechanism_affinity[0] if mechanism_affinity else "unknown",
                        "mechanism_affinity": mechanism_affinity,
                        "attack_affinity": attack_affinity,
                        "match": match.group(0)[:100],
                        "span": match.span()
                    })
            except:
                pass
        
        return results
