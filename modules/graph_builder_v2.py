# modules/graph_builder_v2.py - Zengin Graph Builder
import json
import os
from typing import List, Dict, Any
from modules.signal_plugin import Signal

class GraphBuilderV2:
    def __init__(self, data_dir="data"):
        self.data_dir = data_dir
        self.node_types = self._load_node_types()
        self.attack_chains = self._load_attack_chains()
    
    def _load_node_types(self):
        path = os.path.join(self.data_dir, "node_types.json")
        if os.path.exists(path):
            with open(path, 'r', encoding='utf-8') as f:
                return json.load(f).get("node_types", {})
        return {}
    
    def _load_attack_chains(self):
        return {
            "SQLi_chain": {
                "steps": ["SQ_QUOTE", "SQ_LOGIC", "SQLi", "Database_Access"],
                "types": ["signal", "signal", "attack", "impact"]
            },
            "SSRF_chain": {
                "steps": ["INTERNAL_IP", "METADATA_ENDPOINT", "SSRF", "Internal_Access"],
                "types": ["signal", "signal", "attack", "impact"]
            },
            "Log4j_chain": {
                "steps": ["JNDI_LOOKUP", "LDAP_Request", "Log4j", "RCE"],
                "types": ["signal", "evidence", "attack", "exploit"]
            },
            "XSS_chain": {
                "steps": ["XS_TAG", "DOM_Sink", "XSS", "Client_Execution"],
                "types": ["signal", "evidence", "attack", "impact"]
            },
            "Command_chain": {
                "steps": ["CI_PIPE", "Shell_Execution", "Command_Injection", "Command_Output"],
                "types": ["signal", "evidence", "attack", "evidence"]
            }
        }
    
    def build_graph(self, signals: List[Signal], attack_classes: List[str]) -> Dict[str, Any]:
        """Zengin graph oluştur"""
        nodes = []
        edges = []
        node_ids = set()
        
        # 1. Signal nodes (mevcut)
        for signal in signals:
            node_id = signal.id
            if node_id not in node_ids:
                nodes.append({
                    "id": node_id,
                    "type": "signal",
                    "category": signal.category,
                    "confidence": signal.confidence,
                    "weight": signal.weight,
                    "description": signal.description,
                    "evidence": [
                        {
                            "value": e.value[:50] + "..." if len(e.value) > 50 else e.value,
                            "reason": e.reason,
                            "confidence": e.confidence,
                            "frequency": getattr(e, 'frequency', 1)
                        }
                        for e in signal.evidence[:3]
                    ]
                })
                node_ids.add(node_id)
        
        # 2. Attack nodes (her attack için)
        for attack in attack_classes:
            attack_id = f"attack_{attack}"
            if attack_id not in node_ids:
                nodes.append({
                    "id": attack_id,
                    "type": "attack",
                    "name": attack,
                    "confidence": 0.85,
                    "description": f"{attack} saldırısı",
                    "children": []
                })
                node_ids.add(attack_id)
                
                # Attack -> Signal bağlantıları
                for signal in signals:
                    if self._signal_belongs_to_attack(signal.id, attack):
                        edges.append({
                            "source": signal.id,
                            "target": attack_id,
                            "type": "leads_to",
                            "reason": f"{signal.id} -> {attack}",
                            "weight": 0.8
                        })
        
        # 3. Impact nodes
        for attack in attack_classes:
            impact = self._get_attack_impact(attack)
            if impact:
                impact_id = f"impact_{impact.replace(' ', '_')}"
                if impact_id not in node_ids:
                    nodes.append({
                        "id": impact_id,
                        "type": "impact",
                        "name": impact,
                        "confidence": 0.9,
                        "description": f"{impact} etkisi"
                    })
                    node_ids.add(impact_id)
                
                attack_id = f"attack_{attack}"
                edges.append({
                    "source": attack_id,
                    "target": impact_id,
                    "type": "results_in",
                    "reason": f"{attack} -> {impact}",
                    "weight": 0.9
                })
        
        # 4. Attack chains (zincirler)
        for chain_name, chain_data in self.attack_chains.items():
            steps = chain_data.get("steps", [])
            types = chain_data.get("types", [])
            
            for i in range(len(steps) - 1):
                source = steps[i]
                target = steps[i + 1]
                source_type = types[i] if i < len(types) else "unknown"
                target_type = types[i + 1] if i + 1 < len(types) else "unknown"
                
                # Node var mı kontrol et
                source_exists = any(n["id"] == source for n in nodes)
                target_exists = any(n["id"] == target for n in nodes)
                
                if source_exists and target_exists:
                    edges.append({
                        "source": source,
                        "target": target,
                        "type": "chain_step",
                        "reason": f"{chain_name} step {i+1}",
                        "weight": 0.85
                    })
        
        # 5. Causal chain oluştur
        causal_chain = self._build_causal_chain(edges)
        
        return {
            "nodes": nodes,
            "edges": edges,
            "total_nodes": len(nodes),
            "total_edges": len(edges),
            "node_types_used": list(set(n["type"] for n in nodes)),
            "causal_chain": causal_chain,
            "deduplication_stats": {
                "nodes_deduplicated": len(nodes),
                "edges_deduplicated": len(edges)
            }
        }
    
    def _signal_belongs_to_attack(self, signal_id: str, attack: str) -> bool:
        """Sinyal attack'e ait mi?"""
        # Ontology'den kontrol et
        import os, json
        path = os.path.join(self.data_dir, "ontology.json")
        if os.path.exists(path):
            with open(path, 'r', encoding='utf-8') as f:
                ontology = json.load(f)
                for cls in ontology.get("attack_classes", {}).values():
                    if cls.get("id") == attack or attack in cls.get("subtypes", []):
                        if signal_id in cls.get("signals", []):
                            return True
        return False
    
    def _get_attack_impact(self, attack: str) -> str:
        """Attack impact'ini döndür"""
        import os, json
        path = os.path.join(self.data_dir, "ontology.json")
        if os.path.exists(path):
            with open(path, 'r', encoding='utf-8') as f:
                ontology = json.load(f)
                for cls in ontology.get("attack_classes", {}).values():
                    if cls.get("id") == attack or attack in cls.get("subtypes", []):
                        return cls.get("impact", "")
        return ""
    
    def _build_causal_chain(self, edges: List[Dict]) -> List[Dict]:
        """Causal chain oluştur"""
        chain = []
        for edge in edges:
            if edge["type"] in ["leads_to", "chain_step", "results_in"]:
                chain.append({
                    "from": edge["source"],
                    "to": edge["target"],
                    "type": edge["type"],
                    "reason": edge["reason"],
                    "weight": edge["weight"]
                })
        return chain
