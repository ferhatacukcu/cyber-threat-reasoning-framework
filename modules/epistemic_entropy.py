# epistemic_entropy.py - Entropy tabanlı epistemic state hesaplama

import math
import json

class EpistemicEntropy:
    def __init__(self, signal_graph_path="data/signal_graph.json"):
        with open(signal_graph_path, "r", encoding="utf-8") as f:
            self.signal_graph = json.load(f)["signals"]
    
    def calculate_signal_entropy(self, signals):
        """Sinyallerin dağılım entropisi"""
        if not signals:
            return 1.0
        
        # Mekanizmalara göre sinyal dağılımı
        mechanism_counts = {}
        for signal in signals:
            signal_id = signal.get("id", signal) if isinstance(signal, dict) else signal
            if signal_id in self.signal_graph:
                mech = self.signal_graph[signal_id].get("mechanism", "unknown")
                mechanism_counts[mech] = mechanism_counts.get(mech, 0) + 1
        
        if not mechanism_counts:
            return 1.0
        
        total = sum(mechanism_counts.values())
        entropy = 0.0
        for count in mechanism_counts.values():
            p = count / total
            entropy -= p * math.log2(p)
        
        max_entropy = math.log2(len(mechanism_counts)) if len(mechanism_counts) > 1 else 1.0
        normalized = entropy / max_entropy if max_entropy > 0 else 0.0
        return min(1.0, max(0.0, normalized))
    
    def calculate_conflict_entropy(self, signals):
        """Çelişkili sinyallerin entropisi"""
        if len(signals) < 2:
            return 0.0
        
        conflict_count = 0
        total_pairs = 0
        for i, s1 in enumerate(signals):
            s1_id = s1.get("id", s1) if isinstance(s1, dict) else s1
            for s2 in signals[i+1:]:
                total_pairs += 1
                s2_id = s2.get("id", s2) if isinstance(s2, dict) else s2
                if s2_id in self.signal_graph.get(s1_id, {}).get("conflicts", []):
                    conflict_count += 1
        
        if total_pairs == 0:
            return 0.0
        return conflict_count / total_pairs
    
    def calculate_mechanism_uncertainty(self, reasoning_type, signals):
        """Karar mekanizmasının belirsizliği"""
        if not signals:
            return 1.0
        
        # Sinyallerin mekanizmalarla uyumu
        mechanism_votes = {}
        for signal in signals:
            signal_id = signal.get("id", signal) if isinstance(signal, dict) else signal
            if signal_id in self.signal_graph:
                mech = self.signal_graph[signal_id].get("mechanism", "unknown")
                strength = self.signal_graph[signal_id].get("strength", 0.5)
                mechanism_votes[mech] = mechanism_votes.get(mech, 0) + strength
        
        if not mechanism_votes:
            return 1.0
        
        # En yüksek oy alan mekanizma
        top_mechanism = max(mechanism_votes, key=mechanism_votes.get)
        if top_mechanism == reasoning_type:
            # Uyumlu: belirsizlik düşük
            return max(0.0, 1.0 - (mechanism_votes[top_mechanism] / sum(mechanism_votes.values())))
        else:
            # Uyumsuz: belirsizlik yüksek
            return 0.8
    
    def get_epistemic_state(self, signals, reasoning_type):
        """Epistemic state ve entropy skorlarını hesapla"""
        signal_entropy = self.calculate_signal_entropy(signals)
        conflict_entropy = self.calculate_conflict_entropy(signals)
        mechanism_uncertainty = self.calculate_mechanism_uncertainty(reasoning_type, signals)
        
        # Combined entropy score (0-1 arası)
        combined_entropy = (
            signal_entropy * 0.4 +
            conflict_entropy * 0.3 +
            mechanism_uncertainty * 0.3
        )
        
        # Epistemic state kararı
        if combined_entropy < 0.25:
            state = "sufficient"
        elif combined_entropy < 0.5:
            state = "partial"
        elif combined_entropy < 0.75:
            state = "ambiguous"
        else:
            state = "insufficient"
        
        return {
            "state": state,
            "signal_entropy": round(signal_entropy, 3),
            "conflict_entropy": round(conflict_entropy, 3),
            "mechanism_uncertainty": round(mechanism_uncertainty, 3),
            "combined_entropy": round(combined_entropy, 3)
        }

if __name__ == "__main__":
    ee = EpistemicEntropy()
    
    # Test cases
    test_cases = [
        ([{"id": "SQ_QUOTE"}, {"id": "SQ_LOGIC"}], "flow"),
        ([{"id": "SQ_QUOTE"}, {"id": "TRUST_BOUNDARY"}], "flow"),
        ([{"id": "XS_TAG"}], "render"),
    ]
    
    for signals, rt in test_cases:
        result = ee.get_epistemic_state(signals, rt)
        print(f"Signals: {[s['id'] for s in signals]}")
        print(f"State: {result}")
        print()
