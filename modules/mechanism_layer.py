# modules/mechanism_layer.py - Mechanism Layer (Signal -> Mechanism -> Attack)
import json
import os
from typing import List, Dict, Any

class MechanismLayer:
    def __init__(self, data_dir="data"):
        self.data_dir = data_dir
        self.ontology = {}
        self.signal_to_mechanism = {}
        self.mechanism_to_attack = {}
        self._load_ontology()
        self._build_mappings()
    
    def _load_ontology(self):
        ontology_path = os.path.join(self.data_dir, "ontology.json")
        if os.path.exists(ontology_path):
            with open(ontology_path, 'r', encoding='utf-8') as f:
                self.ontology = json.load(f)
    
    def _build_mappings(self):
        """Signal -> Mechanism -> Attack mapping"""
        for attack_id, attack in self.ontology.get("attack_classes", {}).items():
            mechanism = attack.get("mechanism", "unknown")
            signals = attack.get("signals", [])
            
            # Mechanism -> Attack
            if mechanism not in self.mechanism_to_attack:
                self.mechanism_to_attack[mechanism] = []
            self.mechanism_to_attack[mechanism].append(attack_id)
            
            # Signal -> Mechanism
            for signal in signals:
                if signal not in self.signal_to_mechanism:
                    self.signal_to_mechanism[signal] = []
                if mechanism not in self.signal_to_mechanism[signal]:
                    self.signal_to_mechanism[signal].append(mechanism)
    
    def analyze(self, signals: List[str]) -> Dict[str, Any]:
        """Sinyallerden mechanism çıkar"""
        result = {
            "signals": {},
            "mechanisms": {},
            "attack_paths": [],
            "total_mechanisms": 0
        }
        
        for signal in signals:
            if signal in self.signal_to_mechanism:
                mechanisms = self.signal_to_mechanism[signal]
                result["signals"][signal] = mechanisms
                
                for mechanism in mechanisms:
                    if mechanism not in result["mechanisms"]:
                        result["mechanisms"][mechanism] = []
                    
                    attacks = self.mechanism_to_attack.get(mechanism, [])
                    result["mechanisms"][mechanism].extend(attacks)
                    
                    result["attack_paths"].append({
                        "signal": signal,
                        "mechanism": mechanism,
                        "attacks": attacks
                    })
        
        result["total_mechanisms"] = len(result["mechanisms"])
        result["mechanism_chain"] = self._build_mechanism_chain(result["attack_paths"])
        
        return result
    
    def _build_mechanism_chain(self, paths: List[Dict]) -> List[str]:
        """Mechanism zinciri oluştur"""
        chain = []
        seen = set()
        
        for path in paths:
            mechanism = path.get("mechanism", "unknown")
            if mechanism not in seen:
                seen.add(mechanism)
                chain.append(mechanism)
        
        return chain
    
    def get_attack_by_mechanism(self, mechanism: str) -> List[str]:
        """Mechanism'e göre attack'leri bul"""
        return self.mechanism_to_attack.get(mechanism, [])
