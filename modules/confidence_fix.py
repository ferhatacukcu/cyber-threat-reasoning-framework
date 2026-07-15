# modules/confidence_fix.py - Tutarlı confidence hesaplama

import math

class ConfidenceCalculator:
    def __init__(self):
        self.signal_weights = {
            "SQ_QUOTE": 0.85,
            "SQ_LOGIC": 0.95,
            "XS_TAG": 0.9,
            "XS_EVENT": 0.6,
            "XS_PROTO": 0.85,
            "CI_PIPE": 0.9,
            "PT_DOTDOT": 0.9,
            "TRUST_BOUNDARY": 0.75,
            "PARSER_DIVERGENCE": 0.8,
            "STATE_ANOMALY": 0.7
        }
    
    def calculate_confidence(self, signals, epistemic_state, graph_consistency=1.0):
        """
        final_confidence = (signal_strength - entropy_penalty) * graph_consistency
        """
        if not signals:
            return 0.0, "low"
        
        # Signal strength
        total_weight = sum(self.signal_weights.get(s, 0.5) for s in signals)
        signal_strength = min(total_weight / len(signals), 1.0)
        
        # Entropy penalty
        entropy_map = {"sufficient": 0.0, "partial": 0.3, "ambiguous": 0.6, "insufficient": 0.9}
        entropy_penalty = entropy_map.get(epistemic_state, 0.5)
        
        # Final confidence
        final_conf = (signal_strength - entropy_penalty * 0.5) * graph_consistency
        final_conf = max(0.0, min(1.0, final_conf))
        
        if final_conf >= 0.75:
            level = "high"
        elif final_conf >= 0.5:
            level = "medium"
        else:
            level = "low"
        
        return round(final_conf, 3), level

if __name__ == "__main__":
    calc = ConfidenceCalculator()
    
    test_cases = [
        (["SQ_QUOTE", "SQ_LOGIC"], "sufficient", 1.0),
        (["SQ_QUOTE", "TRUST_BOUNDARY"], "ambiguous", 0.8),
        (["XS_TAG"], "partial", 1.0),
    ]
    
    for signals, state, graph in test_cases:
        score, level = calc.calculate_confidence(signals, state, graph)
        print(f"Signals: {signals}, State: {state} -> {level} ({score})")
