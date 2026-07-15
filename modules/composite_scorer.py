# modules/composite_scorer.py - Composite Scoring System
class CompositeScorer:
    def __init__(self):
        self.weights = {
            "evidence_score": 0.20,
            "context_score": 0.20,
            "graph_score": 0.20,
            "reasoning_score": 0.20,
            "ai_score": 0.20
        }
    
    def calculate(self, entry: dict) -> dict:
        """Kompozit skor hesapla"""
        scores = {}
        
        # 1. Evidence Score
        scores["evidence_score"] = self._calc_evidence_score(entry)
        
        # 2. Context Score
        scores["context_score"] = self._calc_context_score(entry)
        
        # 3. Graph Score
        scores["graph_score"] = self._calc_graph_score(entry)
        
        # 4. Reasoning Score
        scores["reasoning_score"] = entry.get("reasoning_score", 0) / 100
        
        # 5. AI Score
        scores["ai_score"] = entry.get("primary_confidence", 0)
        
        # Final Score (weighted average)
        final_score = 0
        breakdown = []
        for key, value in scores.items():
            weight = self.weights.get(key, 0.2)
            final_score += value * weight
            breakdown.append(f"{key}: {value:.2f} ({weight*100:.0f}%)")
        
        final_score = final_score * 100
        
        return {
            "composite_score": round(final_score, 2),
            "component_scores": scores,
            "breakdown": breakdown,
            "weights": self.weights
        }
    
    def _calc_evidence_score(self, entry: dict) -> float:
        """Evidence skoru"""
        signals = len(entry.get("graph", {}).get("nodes", []))
        if signals == 0:
            return 0
        return min(1.0, signals / 15)
    
    def _calc_context_score(self, entry: dict) -> float:
        """Context skoru"""
        context = entry.get("context_analysis", {})
        confirmed = context.get("confirmed", 0)
        attempts = context.get("attempts", 0)
        total = confirmed + attempts
        if total == 0:
            return 0
        return confirmed / total
    
    def _calc_graph_score(self, entry: dict) -> float:
        """Graph skoru"""
        graph = entry.get("graph", {})
        edges = graph.get("total_edges", 0)
        causal_chain = graph.get("causal_chain", [])
        if edges == 0 and not causal_chain:
            return 0
        edge_score = min(1.0, edges / 20)
        chain_score = min(1.0, len(causal_chain) / 5)
        return (edge_score + chain_score) / 2
