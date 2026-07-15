# modules/reasoning_scorer.py - Reasoning Scorer (Geliştirilmiş)
def attach_score(entry: dict) -> dict:
    scorer = ReasoningScorer()
    result = scorer.calculate(entry)
    entry["reasoning_score"] = result["reasoning_score"]
    entry["reasoning_breakdown"] = result["breakdown"]
    return entry

class ReasoningScorer:
    def __init__(self):
        self.max_score = 100
    
    def calculate(self, entry: dict) -> dict:
        """Reasoning score hesapla - Graph depth + Evidence chain"""
        score = 0
        reasons = []
        
        graph = entry.get("graph", {})
        
        # 1. Observation count
        obs_count = sum(1 for n in graph.get("nodes", []) if n.get("type") == "observation")
        obs_score = min(1.0, obs_count / 3)
        score += obs_score * 20
        reasons.append(f"Observations: {obs_count} ({obs_score:.2f})")
        
        # 2. Hypothesis count
        hyp_count = sum(1 for n in graph.get("nodes", []) if n.get("type") == "hypothesis")
        hyp_score = min(1.0, hyp_count / 3)
        score += hyp_score * 20
        reasons.append(f"Hypotheses: {hyp_count} ({hyp_score:.2f})")
        
        # 3. Mechanism count
        mech_count = sum(1 for n in graph.get("nodes", []) if n.get("type") == "mechanism")
        mech_score = min(1.0, mech_count / 3)
        score += mech_score * 20
        reasons.append(f"Mechanisms: {mech_count} ({mech_score:.2f})")
        
        # 4. Causal chain depth
        causal_chain = graph.get("causal_chain", [])
        chain_depth = len(causal_chain)
        chain_score = min(1.0, chain_depth / 4)
        score += chain_score * 20
        reasons.append(f"Causal chain: {chain_depth} steps ({chain_score:.2f})")
        
        # 5. Reasoning length (total nodes)
        total_nodes = graph.get("total_nodes", 0)
        length_score = min(1.0, total_nodes / 20)
        score += length_score * 20
        reasons.append(f"Reasoning length: {total_nodes} nodes ({length_score:.2f})")
        
        final_score = min(self.max_score, max(0, score))
        
        return {
            "reasoning_score": round(final_score, 2),
            "breakdown": reasons,
            "raw_score": round(score, 2)
        }
