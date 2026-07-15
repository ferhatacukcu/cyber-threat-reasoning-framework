# modules/label_validator.py - Attack type doğrulama

import json
from label_normalizer import LabelNormalizer

class LabelValidator:
    def __init__(self, signal_library_path="data/signal_library.json"):
        with open(signal_library_path, "r", encoding="utf-8") as f:
            self.library = json.load(f)
        
        # Signal → Attack affinity mapping
        self.signal_attack_map = {}
        for s in self.library["signals"]:
            for attack in s.get("attack_affinity", []):
                self.signal_attack_map[s["id"]] = attack
    
    def validate(self, entry):
        """Attack type ile sinyallerin uyumunu kontrol et"""
        attack_type = entry.get("attack_type", "Unknown")
        signals = entry.get("signals", [])
        
        if attack_type == "Unknown":
            return True, "Unknown attack, skip validation"
        
        # Sinyallerden attack tipini çıkar
        signal_attacks = set()
        for signal in signals:
            if signal in self.signal_attack_map:
                signal_attacks.add(self.signal_attack_map[signal])
        
        # Eğer hiçbir sinyal attack ile eşleşmiyorsa uyar
        if attack_type not in signal_attacks:
            # SQ_QUOTE özel durumu (SQLi için)
            if attack_type == "SQLi" and "SQ_QUOTE" in signals:
                return True, "SQLi with SQ_QUOTE is valid"
            
            # XSS özel durumu
            if attack_type in ["XSS", "DOM_XSS"] and any(s in signals for s in ["XS_TAG", "XS_PROTO"]):
                return True, "XSS with XS_TAG/XS_PROTO is valid"
            
            return False, f"Attack type {attack_type} not matched with signals: {signals}"
        
        return True, "OK"
    
    def fix_signals(self, entry):
        """Yanlış sinyalleri temizle"""
        attack_type = entry.get("attack_type", "Unknown")
        signals = entry.get("signals", [])
        
        # Attack type'a göre gereksiz sinyalleri temizle
        if attack_type == "Auth_Bypass":
            # JWT/Auth örneklerinde SQ_QUOTE gereksiz
            signals = [s for s in signals if s != "SQ_QUOTE"]
        
        if attack_type in ["XSS", "DOM_XSS"]:
            # XSS örneklerinde SQ_QUOTE gereksiz
            signals = [s for s in signals if s != "SQ_QUOTE"]
        
        if attack_type == "Log4j":
            # Log4j örneklerinde SQ_QUOTE ve CI_PIPE gereksiz
            signals = [s for s in signals if s not in ["SQ_QUOTE", "CI_PIPE"]]
            # JNDI_LOOKUP varsa, PARSER_DIVERGENCE de eklenebilir
            if "JNDI_LOOKUP" not in signals:
                signals.append("JNDI_LOOKUP")
        
        if attack_type == "SSRF":
            # SSRF örneklerinde SQ_QUOTE gereksiz
            signals = [s for s in signals if s != "SQ_QUOTE"]
            # INTERNAL_IP ve METADATA_ENDPOINT ekle
            if "INTERNAL_IP" not in signals:
                signals.append("INTERNAL_IP")
            if "METADATA_ENDPOINT" not in signals:
                signals.append("METADATA_ENDPOINT")
        
        entry["signals"] = signals
        return entry

if __name__ == "__main__":
    validator = LabelValidator()
    
    test_cases = [
        {"attack_type": "Auth_Bypass", "signals": ["SQ_QUOTE", "TRUST_BOUNDARY"]},
        {"attack_type": "XSS", "signals": ["SQ_QUOTE", "XS_TAG", "XS_PROTO"]},
        {"attack_type": "Log4j", "signals": ["SQ_QUOTE", "CI_PIPE"]},
        {"attack_type": "SSRF", "signals": ["SQ_QUOTE"]},
    ]
    
    for entry in test_cases:
        valid, msg = validator.validate(entry)
        print(f"{entry['attack_type']}: {valid} - {msg}")
        if not valid:
            fixed = validator.fix_signals(entry)
            print(f"  Fixed: {fixed['signals']}")
