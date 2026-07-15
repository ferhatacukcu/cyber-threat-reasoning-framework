# hypothesis_tree.py - Signal relation graph ile hypothesis tree (edges dahil)

import json
import re

class HypothesisTree:
    def __init__(self, signal_graph_path="data/signal_graph.json", signal_library_path="data/signal_library.json"):
        with open(signal_graph_path, "r", encoding="utf-8") as f:
            self.graph = json.load(f)
        self.signals = self.graph["signals"]
        self.dependency_network = self.graph.get("dependency_network", {})
        
        with open(signal_library_path, "r", encoding="utf-8") as f:
            self.signal_library = json.load(f)
        self.signal_patterns = {}
        for s in self.signal_library["signals"]:
            self.signal_patterns[s["id"]] = re.compile(s["regex"], re.IGNORECASE)
    
    def _extract_evidence(self, text, signal_id):
        if signal_id in self.signal_patterns:
            pattern = self.signal_patterns[signal_id]
            match = pattern.search(text)
            if match:
                start = max(0, match.start() - 10)
                end = min(len(text), match.end() + 20)
                return text[start:end].replace('\n', ' ').strip()
        return text[:80].replace('\n', ' ').strip()
    
    def _build_edges(self, tree, signals):
        """Hypothesis tree'den edges oluştur (KESİN ÇÖZÜM)"""
        edges = []
        signal_ids = [s.get("id", s) if isinstance(s, dict) else s for s in signals]
        
        # 1. Her sinyal için dependency edges
        for cause in tree["root"].get("sub_causes", []):
            signal = cause["signal"]
            for dep in cause.get("dependencies", []):
                edges.append({
                    "source": signal,
                    "target": dep["signal"],
                    "type": "depends_on"
                })
        
        # 2. Signal graph'ten causal edges
        for signal_id in signal_ids:
            if signal_id in self.signals:
                sig_data = self.signals[signal_id]
                for cause in sig_data.get("causes", []):
                    if cause in signal_ids or cause in self.signals:
                        edges.append({
                            "source": cause,
                            "target": signal_id,
                            "type": "causes"
                        })
        
        # 3. Conflict edges (çelişkiler)
        for i, s1 in enumerate(signals):
            s1_id = s1.get("id", s1) if isinstance(s1, dict) else s1
            for s2 in signals[i+1:]:
                s2_id = s2.get("id", s2) if isinstance(s2, dict) else s2
                if s2_id in self.signals.get(s1_id, {}).get("conflicts_with", []):
                    edges.append({
                        "source": s1_id,
                        "target": s2_id,
                        "type": "conflicts_with"
                    })
        
        # 4. Dependency network'ten edges
        for signal_id in signal_ids:
            if signal_id in self.dependency_network:
                for dep in self.dependency_network[signal_id]:
                    if dep in signal_ids or dep in self.signals:
                        edges.append({
                            "source": signal_id,
                            "target": dep,
                            "type": "depends_on"
                        })
        
        # Tekrarları temizle (aynı source-target-type çifti olmasın)
        seen = set()
        unique_edges = []
        for edge in edges:
            key = (edge["source"], edge["target"], edge["type"])
            if key not in seen:
                seen.add(key)
                unique_edges.append(edge)
        
        return unique_edges
    
    def generate_tree(self, signals, reasoning_type, text):
        tree = {
            "root": {
                "mechanism": reasoning_type,
                "confidence": 0.0,
                "sub_causes": [],
                "dependencies": []
            }
        }
        
        processed_signals = set()
        
        for signal in signals:
            signal_id = signal.get("id", signal) if isinstance(signal, dict) else signal
            if signal_id in processed_signals:
                continue
            processed_signals.add(signal_id)
            
            if signal_id in self.signals:
                sig_data = self.signals[signal_id]
                
                dependencies = []
                if signal_id in self.dependency_network:
                    for dep in self.dependency_network[signal_id]:
                        if dep in self.signals:
                            dependencies.append({
                                "signal": dep,
                                "description": self.signals[dep].get("description", ""),
                                "strength": self.signals[dep].get("strength", 0.5)
                            })
                
                evidence = self._extract_evidence(text, signal_id)
                
                cause_node = {
                    "signal": signal_id,
                    "causes": sig_data.get("causes", []),
                    "strength": sig_data.get("strength", 0.5),
                    "weight": sig_data.get("weight", 0.5),
                    "evidence": evidence,
                    "mechanism": sig_data.get("mechanism", reasoning_type),
                    "description": sig_data.get("description", ""),
                    "dependencies": dependencies
                }
                tree["root"]["sub_causes"].append(cause_node)
                if dependencies:
                    tree["root"]["dependencies"].extend(dependencies)
        
        # Conflicts
        conflicts = []
        for i, s1 in enumerate(signals):
            s1_id = s1.get("id", s1) if isinstance(s1, dict) else s1
            for s2 in signals[i+1:]:
                s2_id = s2.get("id", s2) if isinstance(s2, dict) else s2
                if s2_id in self.signals.get(s1_id, {}).get("conflicts_with", []):
                    conflicts.append({"signal1": s1_id, "signal2": s2_id})
        
        tree["root"]["conflicts"] = conflicts
        
        # Confidence
        if tree["root"]["sub_causes"]:
            total_weighted = sum(c["weight"] for c in tree["root"]["sub_causes"])
            total_deps = sum(len(c.get("dependencies", [])) for c in tree["root"]["sub_causes"])
            confidence = (total_weighted / len(tree["root"]["sub_causes"])) * (1 + min(0.2, total_deps * 0.05))
            tree["root"]["confidence"] = round(min(1.0, confidence), 3)
        else:
            tree["root"]["confidence"] = 0.5
        
        # ** EDGES'LERİ OLUŞTUR (KESİN) **
        tree["edges"] = self._build_edges(tree, signals)
        
        return tree

if __name__ == "__main__":
    ht = HypothesisTree()
    test_signals = [
        {"id": "SQ_QUOTE"},
        {"id": "SQ_LOGIC"},
        {"id": "XS_TAG"}
    ]
    test_text = "admin' OR '1'='1 -- SQL injection\n<script>alert('XSS')</script> XSS"
    tree = ht.generate_tree(test_signals, "flow", test_text)
    print(json.dumps(tree, indent=2, ensure_ascii=False))
