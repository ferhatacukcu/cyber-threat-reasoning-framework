# modules/mechanism_analyzer.py - Mechanism Layer
import json
import os
from typing import List, Dict, Any

class MechanismAnalyzer:
    def __init__(self, data_dir="data"):
        self.data_dir = data_dir
        self.ontology = {}
        self._load_ontology()
    
    def _load_ontology(self):
        ontology_path = os.path.join(self.data_dir, "ontology.json")
        if os.path.exists(ontology_path):
            with open(ontology_path, 'r', encoding='utf-8') as f:
                self.ontology = json.load(f)
    
    def analyze(self, attack_classes: List[str], signals: List[str]) -> Dict[str, Any]:
        """Attack'ler için mechanism analizi"""
        mechanisms = {}
        chains = []
        
        for attack in attack_classes:
            attack_data = self.ontology.get("attack_classes", {}).get(attack, {})
            mechanism = attack_data.get("mechanism", "unknown")
            flow = attack_data.get("flow_template", [])
            
            mechanisms[attack] = {
                "mechanism": mechanism,
                "flow": flow,
                "signals": attack_data.get("signals", [])
            }
            
            # Flow chain oluştur
            chains.append({
                "attack": attack,
                "mechanism": mechanism,
                "flow_chain": flow
            })
        
        # Flow zincirini birleştir
        main_chain = self._build_main_chain(chains)
        
        return {
            "mechanisms": mechanisms,
            "chains": chains,
            "main_chain": main_chain,
            "total_mechanisms": len(mechanisms)
        }
    
    def _build_main_chain(self, chains: List[Dict]) -> List[str]:
        """Ana flow zincirini oluştur"""
        # Tüm flow'ları birleştir
        all_flows = []
        for chain in chains:
            all_flows.extend(chain.get("flow_chain", []))
        
        # Unique flow adımları
        seen = set()
        main_chain = []
        for step in all_flows:
            if step not in seen:
                seen.add(step)
                main_chain.append(step)
        
        return main_chain
