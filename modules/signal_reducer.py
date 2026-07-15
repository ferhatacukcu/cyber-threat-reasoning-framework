# modules/signal_reducer.py - Multi-label Signal Reducer
import json
import os

class SignalReducer:
    def __init__(self, data_dir="data"):
        self.data_dir = data_dir
        self.ontology = {}
        self.attack_priority = {
            "Log4j": 100,
            "Auth_Bypass": 98,
            "Command_Injection": 95,
            "SQLi": 90,
            "XSS": 85,
            "Path_Traversal": 80,
            "SSRF": 75,
            "State_Anomaly": 70,
            "Blind_SQLi": 88,
            "DOM_XSS": 83,
            "SSTI": 85,
            "XXE": 80,
            "Deserialization": 75
        }
        self._load_ontology()
    
    def _load_ontology(self):
        ontology_path = os.path.join(self.data_dir, "ontology.json")
        if os.path.exists(ontology_path):
            try:
                with open(ontology_path, 'r', encoding='utf-8') as f:
                    self.ontology = json.load(f)
            except:
                self.ontology = {"attack_classes": {}}
    
    def get_attack_classes(self, signals):
        """Tüm attack class'larını döndür - MULTI-LABEL"""
        if not signals:
            return {"classes": [], "primary": "Unknown", "scores": {}}
        
        signal_ids = [s.get("id") if isinstance(s, dict) else s.id for s in signals]
        
        # Tüm attack class'larını bul
        attack_scores = {}
        for attack_id, attack in self.ontology.get("attack_classes", {}).items():
            attack_signals = attack.get("signals", [])
            match_count = sum(1 for sid in signal_ids if sid in attack_signals)
            if match_count > 0:
                priority = attack.get("priority", 50)
                # Score = match_count * priority
                attack_scores[attack_id] = {
                    "score": match_count * priority,
                    "priority": priority,
                    "match_count": match_count,
                    "matched_signals": [sid for sid in signal_ids if sid in attack_signals]
                }
        
        # Ayrıca direkt signal->attack mapping'den de kontrol et
        for signal_id in signal_ids:
            # signal_library.json'dan attack_affinity oku
            attack_affinity = self._get_attack_affinity(signal_id)
            for attack in attack_affinity:
                if attack not in attack_scores:
                    attack_scores[attack] = {
                        "score": 50,
                        "priority": 50,
                        "match_count": 1,
                        "matched_signals": [signal_id]
                    }
                else:
                    attack_scores[attack]["score"] += 10
                    attack_scores[attack]["match_count"] += 1
        
        if not attack_scores:
            return {"classes": [], "primary": "Unknown", "scores": {}}
        
        # Sınıfları score'a göre sırala
        sorted_attacks = sorted(
            attack_scores.items(),
            key=lambda x: (x[1]["score"], x[1]["priority"]),
            reverse=True
        )
        
        classes = [attack for attack, _ in sorted_attacks]
        primary = classes[0] if classes else "Unknown"
        
        return {
            "classes": classes,
            "primary": primary,
            "scores": {k: v["score"] for k, v in attack_scores.items()},
            "matched_signals": {k: v["matched_signals"] for k, v in attack_scores.items()},
            "match_counts": {k: v["match_count"] for k, v in attack_scores.items()}
        }
    
    def _get_attack_affinity(self, signal_id):
        """signal_library.json'dan attack_affinity oku"""
        library_path = os.path.join(self.data_dir, "signal_library.json")
        if os.path.exists(library_path):
            try:
                with open(library_path, 'r', encoding='utf-8') as f:
                    library = json.load(f)
                    for signal in library.get("signals", []):
                        if signal.get("id") == signal_id:
                            return signal.get("attack_affinity", [])
            except:
                pass
        return []
    
    def get_primary_attack(self, signals):
        """Ana attack class'ı döndür"""
        result = self.get_attack_classes(signals)
        return result["primary"]
    
    def reduce_signals(self, signals):
        return signals
