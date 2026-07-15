# modules/observation_extractor.py - Observation Katmanı
import re
import hashlib
from typing import List, Dict, Any

class ObservationExtractor:
    def __init__(self):
        self.observation_patterns = {
            # SQLi Observations
            "database_error": [r"database error", r"SQL syntax", r"error near", r"500.*error"],
            "column_discovery": [r"ORDER BY", r"column.*count", r"UNION.*SELECT"],
            "query_break": [r"admin'--", r"OR.*=.*--", r"';.*--"],
            # Blind SQLi Observations
            "time_delay": [r"SLEEP\(", r"WAITFOR", r"delay", r"seconds.*bekledi"],
            "response_difference": [r"response.*different", r"length.*changed", r"farklı.*cevap"],
            "boolean_response": [r"true.*false", r"if.*then", r"SUBSTRING"],
            # SSRF Observations
            "internal_access": [r"169\.254\.169\.254", r"localhost", r"127\.0\.0\.1"],
            "metadata_response": [r"meta-data", r"instance.*user-data", r"IAM.*credential"],
            # Command Injection Observations
            "command_output": [r"uid=", r"www-data", r"root", r"id;", r"whoami"],
            "shell_execution": [r"çıktısı döndü", r"output.*returned", r";.*cat"],
            # Auth Bypass Observations
            "token_manipulation": [r"Bearer.*eyJ", r"jwt", r"alg.*none"],
            "role_escalation": [r"role.*admin", r"yetki.*yükseldi", r"admin.*oldu"],
            "signature_bypass": [r"imza doğrulanmadı", r"signature.*not.*validated"],
            # Path Traversal Observations
            "file_read": [r"/etc/passwd", r"/etc/shadow", r"boot.ini", r"root:x"],
            "directory_traversal": [r"\.\./\.\./", r"\.\.\\\.\.\\"],
            # XSS Observations
            "script_execution": [r"alert\(", r"onerror", r"onload", r"çalıştı"],
            "dom_manipulation": [r"location\.hash", r"innerHTML", r"document\.cookie"],
            # Log4j Observations
            "jndi_callback": [r"ldap://", r"jndi", r"remote.*request", r"callback"],
            "log_injection": [r"\$\{jndi:", r"\$\{env:", r"\$\{sys:"]
        }
    
    def extract(self, text: str) -> List[Dict[str, Any]]:
        """Text'ten observation'ları çıkar"""
        observations = []
        
        for obs_type, patterns in self.observation_patterns.items():
            for pattern in patterns:
                matches = re.finditer(pattern, text, re.IGNORECASE)
                for match in matches:
                    start = max(0, match.start() - 50)
                    end = min(len(text), match.end() + 50)
                    context = text[start:end].strip()
                    
                    observations.append({
                        "type": obs_type,
                        "value": match.group(0),
                        "context": context,
                        "span": match.span(),
                        "confidence": 0.8 if "error" in obs_type or "execution" in obs_type else 0.6
                    })
        
        return observations
    
    def to_graph_nodes(self, observations: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Observation'ları graph node'larına çevir"""
        nodes = []
        seen = set()
        
        for obs in observations:
            obs_id = f"observation_{obs['type']}_{hashlib.md5(obs['value'].encode()).hexdigest()[:6]}"
            if obs_id not in seen:
                seen.add(obs_id)
                nodes.append({
                    "id": obs_id,
                    "type": "observation",
                    "name": obs["type"],
                    "value": obs["value"],
                    "context": obs["context"],
                    "confidence": obs["confidence"]
                })
        
        return nodes
