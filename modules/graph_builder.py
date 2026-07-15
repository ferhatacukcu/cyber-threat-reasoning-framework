# modules/graph_builder.py - DENSITY KONTROLLÜ GRAPH
import json
import os
import hashlib
from typing import List, Dict, Any
from modules.signal_plugin import Signal
from modules.observation_extractor import ObservationExtractor
from modules.exploit_flow import ExploitFlow
from modules.root_cause import RootCauseExtractor

class GraphBuilder:
    def __init__(self, data_dir="data"):
        self.data_dir = data_dir
        self.ontology = self._load_ontology()
        self.obs_extractor = ObservationExtractor()
        self.exploit_flow = ExploitFlow()
        self.root_cause = RootCauseExtractor()
        self.max_edges_per_node = 3  # DENSITY KONTROLÜ
        
        self.signal_hypothesis_map = {
            "SQ_QUOTE": ["query_break", "string_termination"],
            "SQ_LOGIC": ["boolean_manipulation"],
            "XS_TAG": ["tag_injection", "dom_source"],
            "XS_PROTO": ["protocol_injection"],
            "CI_PIPE": ["command_injection"],
            "PT_DOTDOT": ["path_traversal"],
            "TRUST_BOUNDARY": ["auth_bypass", "role_escalation"],
            "JNDI_LOOKUP": ["jndi_lookup"],
            "INTERNAL_IP": ["internal_access"],
            "METADATA_ENDPOINT": ["metadata_access"]
        }
        
        self.hypothesis_mechanism_map = {
            "query_break": "parser_manipulation",
            "string_termination": "parser_manipulation",
            "boolean_manipulation": "parser_manipulation",
            "tag_injection": "render_injection",
            "dom_source": "dom_manipulation",
            "protocol_injection": "render_injection",
            "command_injection": "shell_metacharacter_interpretation",
            "path_traversal": "path_normalization_failure",
            "auth_bypass": "auth_validation_failure",
            "role_escalation": "auth_validation_failure",
            "jndi_lookup": "jndi_injection",
            "internal_access": "internal_network_access",
            "metadata_access": "internal_network_access"
        }
        
        self.mechanism_attack_map = {
            "parser_manipulation": ["SQLi", "Blind_SQLi"],
            "render_injection": ["XSS"],
            "dom_manipulation": ["DOM_XSS"],
            "shell_metacharacter_interpretation": ["Command_Injection"],
            "path_normalization_failure": ["Path_Traversal"],
            "auth_validation_failure": ["Auth_Bypass"],
            "jndi_injection": ["Log4j"],
            "internal_network_access": ["SSRF"]
        }
        
        self.causal_flow = {
            "SQLi": ["Blind_SQLi"],
            "Blind_SQLi": ["Auth_Bypass"],
            "Auth_Bypass": ["SSRF"],
            "SSRF": ["Command_Injection"],
            "Log4j": ["Command_Injection"],
            "Path_Traversal": ["File_Read"],
            "XSS": ["DOM_XSS"]
        }
    
    def _load_ontology(self):
        path = os.path.join(self.data_dir, "ontology.json")
        if os.path.exists(path):
            with open(path, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {"attack_classes": {}}
    
    def _get_impact(self, attack: str) -> List[str]:
        return self.ontology.get("attack_classes", {}).get(attack, {}).get("impact", [])
    
    def _get_evidence_id(self, value: str) -> str:
        return f"evidence_{hashlib.md5(value.encode()).hexdigest()[:8]}"
    
    def _limit_edges(self, edges: List[Dict]) -> List[Dict]:
        """Her node için max edge sayısını sınırla"""
        edge_count = {}
        limited_edges = []
        
        for edge in edges:
            source = edge["source"]
            if source not in edge_count:
                edge_count[source] = 0
            if edge_count[source] < self.max_edges_per_node:
                edge_count[source] += 1
                limited_edges.append(edge)
        
        return limited_edges
    
    def build_graph(self, signals: List[Signal], attack_classes: List[str] = None,
                    validation_results: Dict = None, text: str = "") -> Dict[str, Any]:
        if attack_classes is None:
            attack_classes = []
        if validation_results is None:
            validation_results = {}
        
        nodes = []
        edges = []
        node_ids = set()
        signal_ids = [s.id for s in signals]
        
        # 1. Observations
        observations = self.obs_extractor.extract(text)
        obs_nodes = self.obs_extractor.to_graph_nodes(observations)
        for node in obs_nodes:
            if node["id"] not in node_ids:
                nodes.append(node)
                node_ids.add(node["id"])
        
        # 2. Signal nodes
        for signal in signals:
            if signal.id not in node_ids:
                nodes.append({
                    "id": signal.id,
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
                        for e in signal.evidence[:2]
                    ]
                })
                node_ids.add(signal.id)
        
        # 3. Hypothesis nodes
        hyp_ids = {}
        for signal_id in signal_ids:
            for hyp in self.signal_hypothesis_map.get(signal_id, []):
                hyp_id = f"hypothesis_{hyp.replace(' ', '_')}"
                if hyp_id not in node_ids:
                    nodes.append({
                        "id": hyp_id,
                        "type": "hypothesis",
                        "name": hyp,
                        "confidence": 0.7
                    })
                    node_ids.add(hyp_id)
                    hyp_ids[hyp] = hyp_id
                
                edges.append({
                    "source": signal_id,
                    "target": hyp_id,
                    "type": "indicates",
                    "confidence": 0.8,
                    "status": "hypothesis",
                    "reason": f"{signal_id} indicates {hyp}"
                })
        
        # 4. Mechanism nodes
        mech_ids = {}
        for hyp in hyp_ids.keys():
            mech = self.hypothesis_mechanism_map.get(hyp)
            if mech:
                mech_id = f"mechanism_{mech.replace(' ', '_')}"
                if mech_id not in node_ids:
                    nodes.append({
                        "id": mech_id,
                        "type": "mechanism",
                        "name": mech,
                        "confidence": 0.85
                    })
                    node_ids.add(mech_id)
                    mech_ids[mech] = mech_id
                
                hyp_id = hyp_ids.get(hyp)
                if hyp_id:
                    edges.append({
                        "source": hyp_id,
                        "target": mech_id,
                        "type": "realized_by",
                        "confidence": 0.85,
                        "status": "confirmed",
                        "reason": f"{hyp} realized by {mech}"
                    })
        
        # 5. Attack nodes
        attack_node_ids = {}
        for attack in attack_classes:
            validation = validation_results.get(attack, {})
            status = validation.get("status", "unknown")
            confidence = validation.get("confidence", 0.5)
            
            attack_id = f"attack_{attack}"
            if attack_id not in node_ids:
                nodes.append({
                    "id": attack_id,
                    "type": "attack_class",
                    "name": attack,
                    "confidence": confidence,
                    "status": status,
                    "runtime_evidence": validation.get("runtime_evidence", 0)
                })
                node_ids.add(attack_id)
                attack_node_ids[attack] = attack_id
            
            # Sadece ilgili mechanism -> attack
            for mech in mech_ids.keys():
                if attack in self.mechanism_attack_map.get(mech, []):
                    mech_id = mech_ids.get(mech)
                    if mech_id:
                        edges.append({
                            "source": mech_id,
                            "target": attack_id,
                            "type": "enables",
                            "confidence": 0.9,
                            "status": "confirmed",
                            "reason": f"{mech} enables {attack}"
                        })
        
        # 6. Attack Flow
        flow = self.exploit_flow.build_flow(text, attack_classes)
        flow_edges = self.exploit_flow.to_graph_edges(flow)
        for edge in flow_edges:
            edges.append(edge)
        
        # 7. Root Cause nodes (SADECE İLGİLİ OLANLAR)
        root_causes = self.root_cause.extract(text, attack_classes)
        root_nodes = self.root_cause.to_graph_nodes(root_causes)
        for node in root_nodes:
            if node["id"] not in node_ids:
                nodes.append(node)
                node_ids.add(node["id"])
        
        # Root Cause -> Attack (SADECE İLGİLİ OLANLAR)
        for attack in attack_classes:
            attack_id = attack_node_ids.get(attack)
            if attack_id:
                for cause in root_causes:
                    cause_id = f"root_cause_{cause}"
                    if cause_id in node_ids:
                        related_attacks = self.root_cause.get_related_attacks(cause)
                        if attack in related_attacks:
                            edges.append({
                                "source": cause_id,
                                "target": attack_id,
                                "type": "causes",
                                "confidence": 0.9,
                                "status": "confirmed",
                                "reason": f"{cause} causes {attack}"
                            })
        
        # 8. Causal chain - Attack Flow (SADECE SEMANTİK OLANLAR)
        for attack in attack_classes:
            attack_id = attack_node_ids.get(attack)
            if attack_id:
                for next_attack in self.causal_flow.get(attack, []):
                    if next_attack in attack_classes:
                        next_id = attack_node_ids.get(next_attack)
                        if next_id:
                            edges.append({
                                "source": attack_id,
                                "target": next_id,
                                "type": "leads_to",
                                "confidence": 0.85,
                                "status": "probable",
                                "reason": f"{attack} leads to {next_attack}"
                            })
                    else:
                        impact_id = f"impact_{next_attack.replace(' ', '_')}"
                        if impact_id not in node_ids:
                            nodes.append({
                                "id": impact_id,
                                "type": "impact",
                                "name": next_attack,
                                "confidence": 0.7,
                                "status": "possible"
                            })
                            node_ids.add(impact_id)
                        
                        edges.append({
                            "source": attack_id,
                            "target": impact_id,
                            "type": "leads_to",
                            "confidence": 0.8,
                            "status": "probable",
                            "reason": f"{attack} leads to {next_attack}"
                        })
        
        # 9. Impact nodes
        for attack in attack_classes:
            attack_id = attack_node_ids.get(attack)
            if attack_id:
                for impact in self._get_impact(attack):
                    impact_id = f"impact_{impact.replace(' ', '_')}"
                    if impact_id not in node_ids:
                        nodes.append({
                            "id": impact_id,
                            "type": "impact",
                            "name": impact,
                            "confidence": 0.6,
                            "status": "possible"
                        })
                        node_ids.add(impact_id)
                    
                    edges.append({
                        "source": attack_id,
                        "target": impact_id,
                        "type": "results_in",
                        "confidence": 0.6,
                        "status": "possible",
                        "reason": f"{attack} results in {impact}"
                    })
        
        # 10. EDGE DENSITY KONTROLÜ - Her node max 3 edge
        edges = self._limit_edges(edges)
        
        # 11. Causal chain
        causal_chain = []
        for edge in edges:
            if edge["type"] in ["leads_to", "results_in", "flow_step"]:
                causal_chain.append({
                    "from": edge["source"],
                    "to": edge["target"],
                    "type": edge["type"],
                    "confidence": edge["confidence"],
                    "status": edge.get("status", "hypothesis"),
                    "reason": edge["reason"]
                })
        
        return {
            "nodes": nodes,
            "edges": edges,
            "total_nodes": len(nodes),
            "total_edges": len(edges),
            "node_types_used": list(set(n["type"] for n in nodes)),
            "observations": len(obs_nodes),
            "hypotheses": len(hyp_ids),
            "mechanisms": len(mech_ids),
            "root_causes": len(root_causes),
            "flow_stages": flow.get("total_stages", 0),
            "flow_sequence": flow.get("sequence", []),
            "causal_chain": causal_chain,
            "deduplication_stats": {
                "nodes_deduplicated": len(nodes),
                "edges_deduplicated": len(edges)
            }
        }
