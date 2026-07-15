# modules/validator.py - Validator (RUNTIME AĞIRLIKLI)
import json
import os
import hashlib
import re
from typing import Dict, List, Any, Optional, Tuple

class Validator:
    def __init__(self, data_dir: str = "data"):
        self.data_dir = data_dir
        self.ontology = self._load_ontology()
        self.last_hash = None
    
    def reset_hash(self):
        self.last_hash = None
    
    def _load_ontology(self) -> Dict:
        path = os.path.join(self.data_dir, "ontology.json")
        if os.path.exists(path):
            with open(path, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {"attack_classes": {}}
    
    def _get_runtime_evidence(self, attack: str) -> List[str]:
        """RUNTIME evidence - ÇALIŞMA ZAMANI KANITLARI (YÜKSEK AĞIRLIK)"""
        runtime_map = {
            "SQLi": [r"database error", r"SQL syntax", r"error near", r"ORDER BY"],
            "Blind_SQLi": [r"SLEEP", r"delay", r"WAITFOR", r"seconds", r"different"],
            "SSRF": [r"169\.254\.169\.254", r"metadata", r"credential", r"IAM"],
            "Command_Injection": [r"uid=", r"www-data", r"root", r"çıktısı döndü"],
            "Auth_Bypass": [r"role.*admin", r"imza doğrulanmadı", r"Bearer.*accepted"],
            "Path_Traversal": [r"/etc/passwd", r"okundu", r"root:x"],
            "XSS": [r"alert\(", r"onerror", r"çalıştı"],
            "DOM_XSS": [r"location\.hash", r"innerHTML", r"alert\("],
            "Log4j": [r"ldap://", r"callback", r"remote.*request"]
        }
        return runtime_map.get(attack, [])
    
    def validate(self, entry: Dict, prev_hash: Optional[str] = None) -> Tuple[bool, str]:
        if prev_hash is not None and self.last_hash is not None:
            if prev_hash != self.last_hash:
                return False, "Hash zinciri bozuldu"
        
        attack_classes = entry.get("attack_classes", [])
        if not attack_classes:
            return False, "Attack class yok"
        
        graph = entry.get("graph", {})
        if not graph.get("nodes"):
            return False, "Graph boş"
        
        text = entry.get("input", "")
        
        validation_results = {}
        
        for attack in attack_classes:
            runtime_patterns = self._get_runtime_evidence(attack)
            
            # RUNTIME EVIDENCE SAY (YÜKSEK AĞIRLIK)
            runtime_count = 0
            for pattern in runtime_patterns:
                if re.search(pattern, text, re.IGNORECASE):
                    runtime_count += 1
            
            # SIGNAL EVIDENCE SAY (DÜŞÜK AĞIRLIK)
            signal_count = 0
            attack_signals = self.ontology.get("attack_classes", {}).get(attack, {}).get("signals", [])
            for node in graph.get("nodes", []):
                if node.get("type") == "signal" and node.get("id") in attack_signals:
                    signal_count += 1
            
            # TOTAL WEIGHTED SCORE (RUNTIME = 1.0, SIGNAL = 0.3)
            weighted_score = (runtime_count * 1.0) + (signal_count * 0.3)
            
            # STATUS
            if runtime_count >= 2:
                status = "confirmed"
                confidence = 0.98
            elif runtime_count >= 1:
                status = "supported"
                confidence = 0.85
            elif weighted_score >= 1.5:
                status = "moderate"
                confidence = 0.70
            elif weighted_score >= 0.8:
                status = "weak"
                confidence = 0.50
            else:
                status = "unsupported"
                confidence = 0.20
            
            validation_results[attack] = {
                "status": status,
                "confidence": round(confidence, 3),
                "runtime_evidence": runtime_count,
                "signal_evidence": signal_count,
                "weighted_score": round(weighted_score, 2)
            }
        
        entry["validation_results"] = validation_results
        
        # Graph update
        for node in graph.get("nodes", []):
            if node.get("type") == "validation":
                attack = node.get("attack")
                if attack in validation_results:
                    result = validation_results[attack]
                    node["status"] = result["status"]
                    node["confidence"] = result["confidence"]
                    node["runtime_evidence"] = result["runtime_evidence"]
        
        hash_data = {
            "attack_classes": sorted(attack_classes),
            "validation_results": validation_results
        }
        self.last_hash = hashlib.sha256(json.dumps(hash_data, sort_keys=True).encode()).hexdigest()
        
        return True, f"Validasyon başarılı ({len(attack_classes)} attack)"
