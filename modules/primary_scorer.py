# modules/primary_scorer.py - Primary Attack Scorer (Multi-Factor)
import json
import os

class PrimaryScorer:
    def __init__(self, data_dir="data"):
        self.data_dir = data_dir
        self.ontology = {}
        self.reasoning_rules = {}
        self._load_configs()
    
    def _load_configs(self):
        # Ontology
        ontology_path = os.path.join(self.data_dir, "ontology.json")
        if os.path.exists(ontology_path):
            with open(ontology_path, 'r', encoding='utf-8') as f:
                self.ontology = json.load(f)
        
        # Reasoning rules
        rules_path = os.path.join(self.data_dir, "reasoning_rules.json")
        if os.path.exists(rules_path):
            with open(rules_path, 'r', encoding='utf-8') as f:
                self.reasoning_rules = json.load(f)
    
    def calculate(self, entry: dict) -> dict:
        """Primary attack hesapla - Multi-Factor"""
        scores = {}
        
        # 1. Her attack için skor hesapla
        for attack in entry.get("attack_classes", []):
            score = self._calculate_attack_score(entry, attack)
            scores[attack] = score
        
        if not scores:
            return {"primary": "Unknown", "confidence": 0.0, "scores": {}}
        
        # 2. En yüksek skorlu attack'ı bul
        sorted_scores = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        primary = sorted_scores[0][0]
        confidence = min(1.0, sorted_scores[0][1] / 100)
        
        return {
            "primary": primary,
            "confidence": confidence,
            "scores": scores,
            "score_breakdown": self._get_breakdown(entry, primary)
        }
    
    def _calculate_attack_score(self, entry: dict, attack: str) -> float:
        """Attack skoru hesapla"""
        score = 0
        reasons = []
        
        # 1. Signal count (raw score)
        signal_count = len([s for s in entry.get("signals", []) if self._signal_belongs_to_attack(s, attack)])
        signal_score = signal_count * 10
        score += signal_score
        reasons.append(f"Signals: {signal_count} ({signal_score})")
        
        # 2. Confirmed evidence bonus
        context = entry.get("context_analysis", {})
        confirmed = context.get("confirmed", 0)
        if confirmed > 0:
            confirmed_bonus = confirmed * 5
            score += confirmed_bonus
            reasons.append(f"Confirmed: {confirmed} ({confirmed_bonus})")
        
        # 3. Execution evidence
        if self._has_execution_evidence(entry, attack):
            score += 20
            reasons.append("Execution evidence: +20")
        
        # 4. Impact bonus
        impact = self._get_attack_impact(attack)
        if impact == "remote_code_execution":
            score += 15
            reasons.append("Impact: RCE +15")
        elif impact == "database_read":
            score += 10
            reasons.append("Impact: DB read +10")
        
        # 5. Reasoning rules bonus
        if attack in self.reasoning_rules.get("rules", {}):
            rule = self.reasoning_rules["rules"][attack]
            if self._meets_requirements(entry, rule):
                score += rule.get("bonus", 0)
                reasons.append(f"Reasoning bonus: +{rule.get('bonus', 0)}")
        
        return score
    
    def _signal_belongs_to_attack(self, signal: str, attack: str) -> bool:
        """Sinyal attack'e ait mi?"""
        for cls in self.ontology.get("attack_classes", {}).values():
            if cls.get("id") == attack or attack in cls.get("subtypes", []):
                if signal in cls.get("signals", []):
                    return True
        return False
    
    def _has_execution_evidence(self, entry: dict, attack: str) -> bool:
        """Execution evidence var mı?"""
        # Context'deki confirmed sinyalleri kontrol et
        context = entry.get("context_analysis", {})
        confirmed = context.get("confirmed", 0)
        return confirmed >= 2
    
    def _get_attack_impact(self, attack: str) -> str:
        """Attack impact'ini döndür"""
        for cls in self.ontology.get("attack_classes", {}).values():
            if cls.get("id") == attack or attack in cls.get("subtypes", []):
                return cls.get("impact", "unknown")
        return "unknown"
    
    def _meets_requirements(self, entry: dict, rule: dict) -> bool:
        """Reasoning rules karşılanıyor mu?"""
        required = rule.get("requires", [])
        # Mevcut evidence'ları kontrol et
        evidence_list = entry.get("evidence_list", [])
        return all(req in evidence_list for req in required)
    
    def _get_breakdown(self, entry: dict, primary: str) -> list:
        """Skor breakdown'ı"""
        # Basit breakdown
        return [
            f"Primary: {primary}",
            f"Signal count: {len(entry.get('signals', []))}",
            f"Confirmed: {entry.get('context_analysis', {}).get('confirmed', 0)}"
        ]
