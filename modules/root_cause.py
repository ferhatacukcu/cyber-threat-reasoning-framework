# modules/root_cause.py - Root Cause Extractor (DOĞRU MAPPING)
import re
from typing import List, Dict, Any

class RootCauseExtractor:
    def __init__(self):
        # DOĞRU Root Cause -> Attack mapping
        self.root_cause_attack_map = {
            "input_validation_missing": ["SQLi", "Blind_SQLi", "SSRF"],
            "unsafe_parser": ["SQLi", "Blind_SQLi"],
            "unsafe_render": ["XSS", "DOM_XSS"],
            "weak_auth_validation": ["Auth_Bypass"],
            "unsafe_command_execution": ["Command_Injection"],
            "path_normalization_failure": ["Path_Traversal"],
            "jndi_injection": ["Log4j"]
        }
        
        self.root_cause_patterns = {
            "input_validation_missing": [
                r"input.*not.*validated", r"unsafe.*input", r"raw.*input",
                r"doğrulama.*yok", r"validation.*missing"
            ],
            "unsafe_parser": [
                r"parser.*error", r"unsafe.*parse", r"parsing.*issue",
                r"parser.*manipulation", r"parse.*failure"
            ],
            "unsafe_render": [
                r"innerHTML", r"unsafe.*render", r"dom.*manipulation",
                r"render.*injection", r"html.*injection"
            ],
            "weak_auth_validation": [
                r"jwt.*none", r"signature.*not.*validated", r"auth.*bypass",
                r"token.*manipulation", r"role.*escalation"
            ],
            "unsafe_command_execution": [
                r"shell.*command", r"unsafe.*exec", r"command.*injection",
                r"shell.*metacharacter", r"exec.*failure"
            ],
            "path_normalization_failure": [
                r"path.*traversal", r"directory.*traversal", r"\.\./",
                r"normalization.*failure", r"file.*access"
            ],
            "jndi_injection": [
                r"jndi.*lookup", r"ldap.*injection", r"unsafe.*jndi",
                r"remote.*class.*loading", r"jndi.*callback"
            ]
        }
    
    def extract(self, text: str, attack_classes: List[str]) -> List[str]:
        """Root cause'ları çıkar - SADECE İLGİLİ OLANLAR"""
        root_causes = []
        
        # Attack -> Root Cause mapping
        attack_root_cause = {
            "SQLi": ["input_validation_missing", "unsafe_parser"],
            "Blind_SQLi": ["input_validation_missing", "unsafe_parser"],
            "XSS": ["unsafe_render"],
            "DOM_XSS": ["unsafe_render"],
            "SSRF": ["input_validation_missing"],
            "Command_Injection": ["unsafe_command_execution"],
            "Path_Traversal": ["path_normalization_failure"],
            "Auth_Bypass": ["weak_auth_validation"],
            "Log4j": ["jndi_injection"]
        }
        
        # Sadece mevcut attack'lerle ilişkili root cause'ları al
        for attack in attack_classes:
            causes = attack_root_cause.get(attack, [])
            for cause in causes:
                if cause not in root_causes:
                    root_causes.append(cause)
        
        # Text'ten ek root cause'lar bul (sadece mevcut attack'lerle ilişkili)
        for cause, patterns in self.root_cause_patterns.items():
            # Bu root cause hangi attack'lerle ilişkili?
            related_attacks = self.root_cause_attack_map.get(cause, [])
            if any(a in attack_classes for a in related_attacks):
                for pattern in patterns:
                    if re.search(pattern, text, re.IGNORECASE):
                        if cause not in root_causes:
                            root_causes.append(cause)
                        break
        
        return list(set(root_causes))
    
    def get_related_attacks(self, root_cause: str) -> List[str]:
        """Root cause ile ilişkili attack'leri döndür"""
        return self.root_cause_attack_map.get(root_cause, [])
    
    def to_graph_nodes(self, root_causes: List[str]) -> List[Dict[str, Any]]:
        """Root cause'ları graph node'larına çevir"""
        nodes = []
        for cause in root_causes:
            nodes.append({
                "id": f"root_cause_{cause}",
                "type": "root_cause",
                "name": cause,
                "confidence": 0.9,
                "related_attacks": self.get_related_attacks(cause)
            })
        return nodes
