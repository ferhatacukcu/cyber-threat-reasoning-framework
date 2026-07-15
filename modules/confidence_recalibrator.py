# modules/confidence_recalibrator.py - Confidence recalibration (yeni eşikler)

import math

class ConfidenceRecalibrator:
    def __init__(self):
        self.signal_weights = {
            "SQ_QUOTE": 0.85,
            "SQ_LOGIC": 0.95,
            "XS_TAG": 0.9,
            "XS_EVENT": 0.95,
            "XS_PROTO": 0.85,
            "CI_PIPE": 0.9,
            "PT_DOTDOT": 0.9,
            "TRUST_BOUNDARY": 0.75,
            "STATE_ANOMALY": 0.7,
            "PARSER_DIVERGENCE": 0.8,
            "JNDI_LOOKUP": 0.95,
            "INTERNAL_IP": 0.85,
            "METADATA_ENDPOINT": 0.9
        }
        
        # Attack-specific weights
        self.attack_weights = {
            "SQLi": {"key_signal": "SQ_QUOTE", "bonus": 0.15},
            "XSS": {"key_signal": "XS_TAG", "bonus": 0.15},
            "Auth_Bypass": {"key_signal": "TRUST_BOUNDARY", "bonus": 0.1},
            "Log4j": {"key_signal": "JNDI_LOOKUP", "bonus": 0.2},
            "SSRF": {"key_signal": "INTERNAL_IP", "bonus": 0.15},
            "Path_Traversal": {"key_signal": "PT_DOTDOT", "bonus": 0.15},
            "Command_Injection": {"key_signal": "CI_PIPE", "bonus": 0.15}
        }
        
        # YENİ EŞİKLER (daha esnek)
        self.thresholds = {
            "high": 0.65,
            "medium": 0.35,
            "low": 0.0
        }
    
    def calculate_confidence(self, signals, attack_type, epistemic_state, graph_consistency=1.0):
        if not signals:
            return 0.0, "low"
        
        # 1. Signal strength
        total_weight = sum(self.signal_weights.get(s, 0.5) for s in signals)
        signal_strength = min(total_weight / len(signals), 1.0)
        
        # 2. Attack bonus
        attack_bonus = 0.0
        if attack_type in self.attack_weights:
            key_signal = self.attack_weights[attack_type]["key_signal"]
            if key_signal in signals:
                attack_bonus = self.attack_weights[attack_type]["bonus"]
        
        # 3. Entropy penalty
        entropy_map = {"sufficient": 0.0, "partial": 0.15, "ambiguous": 0.3, "insufficient": 0.5}
        entropy_penalty = entropy_map.get(epistemic_state, 0.3)
        
        # 4. Graph consistency factor
        graph_factor = max(0.5, min(1.0, graph_consistency))
        
        # Final confidence
        raw_conf = signal_strength + attack_bonus - entropy_penalty
        final_conf = max(0.0, min(1.0, raw_conf)) * graph_factor
        
        if final_conf >= self.thresholds["high"]:
            level = "high"
        elif final_conf >= self.thresholds["medium"]:
            level = "medium"
        else:
            level = "low"
        
        return round(final_conf, 3), level

if __name__ == "__main__":
    recalibrator = ConfidenceRecalibrator()
    
    test_cases = [
        (["SQ_QUOTE", "SQ_LOGIC"], "SQLi", "sufficient", 1.0),
        (["XS_TAG", "XS_PROTO"], "XSS", "partial", 1.0),
        (["TRUST_BOUNDARY"], "Auth_Bypass", "sufficient", 0.9),
        (["JNDI_LOOKUP"], "Log4j", "sufficient", 1.0),
        (["INTERNAL_IP"], "SSRF", "partial", 1.0),
    ]
    
    for signals, attack, state, graph in test_cases:
        score, level = recalibrator.calculate_confidence(signals, attack, state, graph)
        print(f"{attack}: {signals} -> {level} ({score})")
