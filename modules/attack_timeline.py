# modules/attack_timeline.py - Attack Timeline Builder
from typing import List, Dict, Any

class AttackTimeline:
    def __init__(self):
        self.attack_order = {
            "Recon": 0,
            "Initial_Access": 1,
            "Execution": 2,
            "Privilege_Escalation": 3,
            "Credential_Access": 4,
            "Lateral_Movement": 5,
            "Persistence": 6,
            "Collection": 7,
            "Exfiltration": 8
        }
        
        self.attack_stage_map = {
            "SQ_QUOTE": "Initial_Access",
            "SQ_LOGIC": "Initial_Access",
            "XS_TAG": "Execution",
            "XS_EVENT": "Execution",
            "XS_PROTO": "Execution",
            "CI_PIPE": "Execution",
            "PT_DOTDOT": "Initial_Access",
            "TRUST_BOUNDARY": "Privilege_Escalation",
            "INTERNAL_IP": "Recon",
            "METADATA_ENDPOINT": "Recon",
            "JNDI_LOOKUP": "Execution",
            "PARSER_DIVERGENCE": "Execution",
            "TEMPLATE_INJECTION": "Execution",
            "ENV_VAR": "Collection"
        }
    
    def build_timeline(self, signals: List[str], causal_chain: List[Dict]) -> Dict[str, Any]:
        """Attack timeline oluştur"""
        timeline = {
            "stages": [],
            "sequence": [],
            "total_stages": 0,
            "first_attack": None,
            "last_attack": None
        }
        
        # 1. Sinyalleri stage'lere göre grupla
        stage_signals = {}
        for signal in signals:
            stage = self.attack_stage_map.get(signal, "Unknown")
            if stage not in stage_signals:
                stage_signals[stage] = []
            stage_signals[stage].append(signal)
        
        # 2. Stage'leri sırala
        sorted_stages = sorted(
            [(s, stage_signals[s]) for s in stage_signals.keys() if s != "Unknown"],
            key=lambda x: self.attack_order.get(x[0], 99)
        )
        
        # 3. Timeline oluştur
        for stage, sigs in sorted_stages:
            timeline["stages"].append({
                "stage": stage,
                "signals": sigs,
                "count": len(sigs)
            })
            timeline["sequence"].append(stage)
        
        # 4. Causal chain'den sıralama kontrolü
        if causal_chain:
            chain_signals = []
            for edge in causal_chain:
                if edge.get("from") not in chain_signals:
                    chain_signals.append(edge.get("from"))
                if edge.get("to") not in chain_signals:
                    chain_signals.append(edge.get("to"))
            
            # Chain'deki sinyallerin stage'lerini kontrol et
            chain_stages = []
            for sig in chain_signals:
                stage = self.attack_stage_map.get(sig, "Unknown")
                if stage not in chain_stages:
                    chain_stages.append(stage)
            
            timeline["chain_stages"] = chain_stages
        
        timeline["total_stages"] = len(timeline["stages"])
        if timeline["stages"]:
            timeline["first_attack"] = timeline["stages"][0]["stage"]
            timeline["last_attack"] = timeline["stages"][-1]["stage"]
        
        return timeline
