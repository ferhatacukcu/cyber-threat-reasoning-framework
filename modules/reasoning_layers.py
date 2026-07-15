# modules/reasoning_layers.py - Observation + Hypothesis + Mechanism
import re
from typing import List, Dict, Any

class ReasoningLayers:
    def __init__(self):
        self.observation_patterns = {
            "SQLi": {
                "observations": [
                    {"pattern": r"500 Internal Server Error", "hypothesis": "column_mismatch", "mechanism": "parser_manipulation"},
                    {"pattern": r"syntax error|error near", "hypothesis": "query_break", "mechanism": "parser_manipulation"},
                    {"pattern": r"ORDER BY", "hypothesis": "column_count_discovery", "mechanism": "parser_manipulation"},
                    {"pattern": r"UNION SELECT", "hypothesis": "union_attack", "mechanism": "parser_manipulation"}
                ]
            },
            "Blind_SQLi": {
                "observations": [
                    {"pattern": r"SLEEP|delay|WAITFOR", "hypothesis": "time_based_inference", "mechanism": "timing_side_channel"},
                    {"pattern": r"response.*different|length.*changed", "hypothesis": "boolean_inference", "mechanism": "timing_side_channel"},
                    {"pattern": r"SUBSTRING", "hypothesis": "character_inference", "mechanism": "timing_side_channel"}
                ]
            },
            "SSRF": {
                "observations": [
                    {"pattern": r"169\.254\.169\.254|metadata", "hypothesis": "metadata_access", "mechanism": "internal_network_access"},
                    {"pattern": r"IAM|credential|token", "hypothesis": "credential_discovery", "mechanism": "internal_network_access"},
                    {"pattern": r"instance.*user-data", "hypothesis": "cloud_metadata", "mechanism": "internal_network_access"}
                ]
            },
            "Command_Injection": {
                "observations": [
                    {"pattern": r"uid=|www-data|root", "hypothesis": "command_execution", "mechanism": "shell_metacharacter_interpretation"},
                    {"pattern": r"whoami|id;|cat", "hypothesis": "command_injection", "mechanism": "shell_metacharacter_interpretation"},
                    {"pattern": r"çıktısı döndü|output.*returned", "hypothesis": "command_output", "mechanism": "shell_metacharacter_interpretation"}
                ]
            },
            "Log4j": {
                "observations": [
                    {"pattern": r"jndi|ldap://", "hypothesis": "jndi_lookup", "mechanism": "jndi_injection"},
                    {"pattern": r"callback|remote.*request", "hypothesis": "remote_callback", "mechanism": "jndi_injection"},
                    {"pattern": r"LDAP isteği|ldap.*request", "hypothesis": "ldap_connection", "mechanism": "jndi_injection"}
                ]
            },
            "Auth_Bypass": {
                "observations": [
                    {"pattern": r"Bearer|eyJ[A-Za-z0-9_-]+", "hypothesis": "jwt_manipulation", "mechanism": "auth_validation_failure"},
                    {"pattern": r"role.*admin|yetki.*yükseldi", "hypothesis": "role_escalation", "mechanism": "auth_validation_failure"},
                    {"pattern": r"imza doğrulanmadı|signature.*not.*validated", "hypothesis": "signature_bypass", "mechanism": "auth_validation_failure"}
                ]
            },
            "Path_Traversal": {
                "observations": [
                    {"pattern": r"/etc/passwd|/etc/shadow|boot.ini", "hypothesis": "file_access", "mechanism": "path_normalization_failure"},
                    {"pattern": r"okundu|read.*file", "hypothesis": "file_read", "mechanism": "path_normalization_failure"},
                    {"pattern": r"\.\./\.\./", "hypothesis": "directory_traversal", "mechanism": "path_normalization_failure"}
                ]
            },
            "XSS": {
                "observations": [
                    {"pattern": r"alert\(|onerror|onload", "hypothesis": "script_execution", "mechanism": "render_injection"},
                    {"pattern": r"<script|<img|<svg", "hypothesis": "tag_injection", "mechanism": "render_injection"},
                    {"pattern": r"javascript:", "hypothesis": "protocol_injection", "mechanism": "render_injection"}
                ]
            },
            "DOM_XSS": {
                "observations": [
                    {"pattern": r"location\.hash", "hypothesis": "dom_source", "mechanism": "dom_manipulation"},
                    {"pattern": r"innerHTML", "hypothesis": "dom_sink", "mechanism": "dom_manipulation"},
                    {"pattern": r"document\.cookie", "hypothesis": "cookie_theft", "mechanism": "dom_manipulation"}
                ]
            }
        }
    
    def extract_layers(self, text: str, attack_classes: List[str]) -> Dict[str, Any]:
        """Observation + Hypothesis + Mechanism extract"""
        result = {
            "observations": [],
            "hypotheses": [],
            "mechanisms": [],
            "chains": []
        }
        
        for attack in attack_classes:
            if attack in self.observation_patterns:
                obs_list = self.observation_patterns[attack]["observations"]
                for obs in obs_list:
                    if re.search(obs["pattern"], text, re.IGNORECASE):
                        result["observations"].append({
                            "attack": attack,
                            "observation": obs["pattern"],
                            "hypothesis": obs["hypothesis"],
                            "mechanism": obs["mechanism"]
                        })
                        result["hypotheses"].append(obs["hypothesis"])
                        result["mechanisms"].append(obs["mechanism"])
        
        # Unique lists
        result["hypotheses"] = list(set(result["hypotheses"]))
        result["mechanisms"] = list(set(result["mechanisms"]))
        
        # Build chains
        for obs in result["observations"]:
            result["chains"].append({
                "observation": obs["observation"],
                "signal": "detected",
                "hypothesis": obs["hypothesis"],
                "mechanism": obs["mechanism"],
                "attack": obs["attack"]
            })
        
        return result
