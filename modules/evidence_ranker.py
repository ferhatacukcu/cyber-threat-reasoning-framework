# modules/evidence_ranker.py - Evidence Ranker
from typing import Dict, List, Any

class EvidenceRanker:
    def __init__(self):
        self.evidence_weights = {
            # SQL Injection
            "SQ_QUOTE": 0.6,
            "SQ_LOGIC": 0.7,
            "UNION": 0.8,
            "SLEEP": 0.9,
            "SUBSTRING": 0.85,
            "TIME_DELAY": 0.9,
            "DATABASE_ERROR": 0.95,
            
            # XSS
            "XS_TAG": 0.7,
            "XS_EVENT": 0.8,
            "XS_PROTO": 0.75,
            "INNERHTML_SINK": 0.9,
            "LOCATION_HASH_SOURCE": 0.85,
            "EXECUTION_CONFIRMED": 1.0,
            
            # Command Injection
            "CI_PIPE": 0.8,
            "COMMAND_OUTPUT": 0.95,
            "UID_CHANGE": 0.9,
            
            # SSRF
            "INTERNAL_IP": 0.7,
            "METADATA_ENDPOINT": 0.85,
            "CREDENTIAL_RETURNED": 0.95,
            
            # Path Traversal
            "PT_DOTDOT": 0.8,
            "FILE_ACCESS": 0.9,
            
            # Auth Bypass
            "TRUST_BOUNDARY": 0.7,
            "ROLE_CHANGE": 0.9,
            "UNAUTHORIZED_ACCESS": 0.85,
            
            # Log4j
            "JNDI_LOOKUP": 0.85,
            "LDAP_CONNECTION": 0.9
        }
        
        self.context_bonus = {
            "confirmed": 0.2,
            "runtime_evidence": 0.15,
            "attempted": 0.05,
            "documentation": -0.3
        }
    
    def rank_evidence(self, signal_id: str, context_type: str) -> float:
        """Evidence ağırlığını hesapla"""
        base_weight = self.evidence_weights.get(signal_id, 0.5)
        context_bonus = self.context_bonus.get(context_type, 0.0)
        
        return max(0.1, min(1.0, base_weight + context_bonus))
    
    def rank_attack_evidence(self, attack: str, signals: List[Dict]) -> float:
        """Attack için toplam evidence ağırlığını hesapla"""
        total_weight = 0.0
        count = 0
        
        for signal in signals:
            signal_id = signal.get("id", "")
            context_type = signal.get("context_type", "attempted")
            
            weight = self.rank_evidence(signal_id, context_type)
            total_weight += weight
            count += 1
        
        return total_weight / count if count > 0 else 0.0
