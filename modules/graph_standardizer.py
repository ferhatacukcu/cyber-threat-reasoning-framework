# modules/graph_standardizer.py - Dinamik graph standardizasyonu

import json
import os
from label_normalizer import LabelNormalizer

class GraphStandardizer:
    def __init__(self, rules_path="data/graph_rules.json"):
        with open(rules_path, "r", encoding="utf-8") as f:
            self.rules = json.load(f)
        
        self.normalizer = LabelNormalizer()
    
    def standardize_graph(self, entry):
        """reasoning_graph'ı standartlaştır"""
        if "reasoning_graph" not in entry:
            return entry
        
        graph = entry["reasoning_graph"]
        nodes = graph.get("nodes", [])
        edges = graph.get("edges", [])
        
        # Temizle
        clean_nodes = []
        node_ids = set()
        
        for node in nodes:
            if node.get("type") == "signal":
                clean_nodes.append(node)
                node_ids.add(node["id"])
            elif node.get("type") == "abstract_concept":
                if any(e["source"] == node["id"] or e["target"] == node["id"] for e in edges):
                    clean_nodes.append(node)
                    node_ids.add(node["id"])
        
        clean_edges = []
        for edge in edges:
            if edge["source"] in node_ids and edge["target"] in node_ids:
                clean_edges.append(edge)
        
        # Attack class
        attack_type = entry.get("attack_type", "Unknown")
        expected_reasoning = entry.get("expected_reasoning", "unknown")
        
        entry["reasoning_graph"] = {
            "nodes": clean_nodes,
            "edges": clean_edges,
            "attack_class": attack_type,
            "expected_reasoning": expected_reasoning,
            "causal_chain": self._build_causal_chain(clean_edges)
        }
        
        return entry
    
    def _build_causal_chain(self, edges):
        """Neden-sonuç zinciri"""
        if not edges:
            return []
        
        sources = set(e["source"] for e in edges)
        targets = set(e["target"] for e in edges)
        start_nodes = sources - targets
        
        chains = []
        for start in start_nodes:
            path = [start]
            current = start
            while True:
                next_nodes = [e["target"] for e in edges if e["source"] == current]
                if not next_nodes:
                    break
                path.append(next_nodes[0])
                current = next_nodes[0]
            chains.append(path)
        
        return chains

if __name__ == "__main__":
    standardizer = GraphStandardizer()
    
    test_entry = {
        "reasoning_graph": {
            "nodes": [
                {"id": "SQ_QUOTE", "type": "signal"},
                {"id": "PARSER_DIVERGENCE", "type": "abstract_concept"}
            ],
            "edges": [
                {"source": "PARSER_DIVERGENCE", "target": "SQ_QUOTE", "type": "causes"}
            ]
        },
        "input": "admin' OR '1'='1"
    }
    
    result = standardizer.standardize_graph(test_entry)
    print(json.dumps(result, indent=2, ensure_ascii=False))
