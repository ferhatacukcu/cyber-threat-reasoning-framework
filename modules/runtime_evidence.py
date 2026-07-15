# modules/runtime_evidence.py - Attack-specific Runtime Evidence
import re
from typing import Dict, List, Tuple

class RuntimeEvidence:
    def __init__(self):
        self.attack_patterns = {
            "Command_Injection": [
                r"uid=[0-9]+",
                r"www-data",
                r"root",
                r"id;",
                r"whoami",
                r"çalıştırıldı",
                r"executed",
                r"output"
            ],
            "SSRF": [
                r"169\.254\.169\.254",
                r"metadata",
                r"IAM credential",
                r"credential",
                r"instance"
            ],
            "DOM_XSS": [
                r"alert\(",
                r"innerHTML",
                r"onerror",
                r"onload",
                r"location\.hash",
                r"document\.cookie"
            ],
            "XSS": [
                r"alert\(",
                r"<script>",
                r"onerror",
                r"onload"
            ],
            "SQLi": [
                r"SLEEP\(",
                r"delay",
                r"database error",
                r"SQL syntax",
                r"UNION",
                r"SUBSTRING"
            ],
            "Blind_SQLi": [
                r"SLEEP\(",
                r"delay",
                r"WAITFOR",
                r"5 seconds",
                r"response.*different"
            ],
            "Log4j": [
                r"jndi",
                r"ldap://",
                r"JNDI",
                r"lookup",
                r"remote.*request"
            ],
            "Path_Traversal": [
                r"\.\./\.\./",
                r"/etc/passwd",
                r"/etc/shadow",
                r"boot\.ini",
                r"read"
            ],
            "Auth_Bypass": [
                r"role.*admin",
                r"jwt",
                r"Bearer",
                r"token",
                r"signature.*not.*validated"
            ]
        }
    
    def get_evidence(self, attack: str, text: str) -> Tuple[int, int]:
        """Attack için runtime evidence sayısını hesapla"""
        patterns = self.attack_patterns.get(attack, [])
        if not patterns:
            return 0, 0
        
        found = 0
        for pattern in patterns:
            if re.search(pattern, text, re.IGNORECASE):
                found += 1
        
        return found, len(patterns)
