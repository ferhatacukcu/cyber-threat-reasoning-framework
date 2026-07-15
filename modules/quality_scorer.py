# modules/quality_scorer.py - Quality Scorer (Zenginleştirilmiş)
from typing import Dict, List, Any

class QualityScorer:
    def __init__(self):
        self.max_score = 100
    
    def calculate(self, entry: dict) -> dict:
        """Quality score hesapla - Graph + Evidence + Context"""
        score = 0
        reasons = []
        
        # 1. Graph density (node/edge oranı)
        graph = entry.get("graph", {})
        nodes = graph.get("total_nodes", 0)
        edges = graph.get("total_edges", 0)
        
        if nodes > 0:
            density = edges / nodes if nodes > 0 else 0
            density_score = min(1.0, density)
            score += density_score * 20
            reasons.append(f"Graph density: {density:.2f} ({density_score:.2f})")
        
        # 2. Evidence diversity
        node_types = graph.get("node_types_used", [])
        diversity = len(set(node_types)) / 8  # 8 tip
        diversity_score = min(1.0, diversity)
        score += diversity_score * 20
        reasons.append(f"Node diversity: {len(set(node_types))}/8 ({diversity_score:.2f})")
        
        # 3. Mechanism count
        mechanism_count = sum(1 for n in graph.get("nodes", []) if n.get("type") == "mechanism")
        mechanism_score = min(1.0, mechanism_count / 3)
        score += mechanism_score * 15
        reasons.append(f"Mechanisms: {mechanism_count} ({mechanism_score:.2f})")
        
        # 4. Observation count
        obs_count = sum(1 for n in graph.get("nodes", []) if n.get("type") == "observation")
        obs_score = min(1.0, obs_count / 2)
        score += obs_score * 15
        reasons.append(f"Observations: {obs_count} ({obs_score:.2f})")
        
        # 5. Validation success
        validation = entry.get("validation_results", {})
        supported = sum(1 for v in validation.values() if v.get("status") == "supported")
        total = len(validation)
        if total > 0:
            validation_score = supported / total
            score += validation_score * 15
            reasons.append(f"Validation: {supported}/{total} ({validation_score:.2f})")
        
        # 6. Context confidence
        context = entry.get("context_analysis", {})
        confirmed = context.get("confirmed", 0)
        attempts = context.get("attempts", 0)
        total_ctx = confirmed + attempts
        if total_ctx > 0:
            context_score = confirmed / total_ctx
            score += context_score * 10
            reasons.append(f"Context: {confirmed}/{total_ctx} ({context_score:.2f})")
        
        # 7. Causal chain depth
        causal_chain = graph.get("causal_chain", [])
        chain_depth = len(causal_chain)
        chain_score = min(1.0, chain_depth / 5)
        score += chain_score * 5
        reasons.append(f"Causal chain: {chain_depth} steps ({chain_score:.2f})")
        
        final_score = min(self.max_score, max(0, score))
        
        if final_score >= 80:
            quality_class = "excellent"
        elif final_score >= 60:
            quality_class = "high"
        elif final_score >= 40:
            quality_class = "medium"
        elif final_score >= 20:
            quality_class = "low"
        else:
            quality_class = "poor"
        
        return {
            "quality_score": round(final_score, 2),
            "quality_class": quality_class,
            "breakdown": reasons,
            "raw_score": round(score, 2)
        }
