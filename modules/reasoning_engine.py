# modules/reasoning_engine.py - Gelişmiş Reasoning Engine
import json
import os
from typing import List, Dict, Any
from modules.evidence_typer import EvidenceTyper

class ReasoningEngine:
    def __init__(self, data_dir="data"):
        self.data_dir = data_dir
        self.ontology = self._load_ontology()
        self.evidence_typer = EvidenceTyper()
    
    def _load_ontology(self):
        path = os.path.join(self.data_dir, "ontology.json")
        if os.path.exists(path):
            with open(path, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {"attack_classes": {}, "evidence_types": {}, "negative_evidence": {}}
    
    def _get_attack_data(self, attack: str) -> Dict:
        return self.ontology.get("attack_classes", {}).get(attack, {})
    
    def _get_evidence_type_data(self, ev_type: str) -> Dict:
        return self.ontology.get("evidence_types", {}).get(ev_type, {})
    
    def _get_negative_evidence_data(self, ev_type: str) -> Dict:
        return self.ontology.get("negative_evidence", {}).get(ev_type, {})
    
    def _get_evidence_required(self, attack: str) -> List[Dict]:
        return self._get_attack_data(attack).get("evidence_required", [])
    
    def _get_negative_evidence(self, attack: str) -> List[str]:
        return self._get_attack_data(attack).get("negative_evidence", [])
    
    def _get_mechanism(self, attack: str) -> str:
        return self._get_attack_data(attack).get("mechanism", "unknown")
    
    def _get_parent(self, attack: str) -> str:
        return self._get_attack_data(attack).get("parent", None)
    
    def _get_implies(self, attack: str) -> List[str]:
        return self._get_attack_data(attack).get("implies", [])
    
    def _get_conflicts(self, attack: str) -> List[str]:
        return self._get_attack_data(attack).get("conflicts", [])
    
    def _get_requires(self, attack: str) -> List[str]:
        return self._get_attack_data(attack).get("requires", [])
    
    def _get_next_step(self, attack: str) -> List[str]:
        return self._get_attack_data(attack).get("next_step", [])
    
    def _get_similar_to(self, attack: str) -> List[str]:
        return self._get_attack_data(attack).get("similar_to", [])
    
    def _get_counter_evidence(self, ev_type: str) -> List[str]:
        return self._get_evidence_type_data(ev_type).get("counter_evidence", [])
    
    def _get_implies_evidence(self, ev_type: str) -> List[str]:
        return self._get_evidence_type_data(ev_type).get("implies", [])
    
    def _get_reliability(self, ev_type: str) -> float:
        data = self._get_evidence_type_data(ev_type)
        return data.get("reliability", 0.5)
    
    def _get_evidence_source(self, ev_type: str) -> List[str]:
        data = self._get_evidence_type_data(ev_type)
        return data.get("source", ["unknown"])
    
    def _calculate_confidence(self, positive_evidence: List[str], negative_evidence: List[str], attack: str) -> Dict:
        """Gelişmiş confidence hesaplama"""
        # 1. Positive evidence score (weighted)
        pos_weight = 0
        pos_reliability = 0
        pos_count = 0
        
        for ev in positive_evidence:
            ev_data = self._get_evidence_type_data(ev)
            weight = ev_data.get("weight", 0.5)
            reliability = ev_data.get("reliability", 0.5)
            pos_weight += weight
            pos_reliability += reliability
            pos_count += 1
        
        avg_pos_weight = pos_weight / pos_count if pos_count > 0 else 0
        avg_pos_reliability = pos_reliability / pos_count if pos_count > 0 else 0
        
        # 2. Negative evidence score
        neg_weight = 0
        neg_reliability = 0
        neg_count = 0
        
        for ev in negative_evidence:
            ev_data = self._get_negative_evidence_data(ev)
            weight = ev_data.get("weight", 0)
            reliability = ev_data.get("reliability", 0.5)
            neg_weight += abs(weight)
            neg_reliability += reliability
            neg_count += 1
        
        avg_neg_weight = neg_weight / neg_count if neg_count > 0 else 0
        avg_neg_reliability = neg_reliability / neg_count if neg_count > 0 else 0
        
        # 3. Critical evidence detection
        critical_evidence = ["EXECUTION_CONFIRMED", "COMMAND_OUTPUT", "CREDENTIAL_RETURNED"]
        has_critical = any(ev in critical_evidence for ev in positive_evidence)
        
        # 4. Final confidence
        base_confidence = avg_pos_weight * avg_pos_reliability
        
        # Critical evidence bonus
        if has_critical:
            base_confidence = max(base_confidence, 0.85)
        
        # Negative evidence penalty
        penalty = avg_neg_weight * avg_neg_reliability * 0.5
        final_confidence = max(0.1, min(1.0, base_confidence - penalty))
        
        # 5. Status
        if final_confidence >= 0.9:
            status = "confirmed"
        elif final_confidence >= 0.75:
            status = "strong"
        elif final_confidence >= 0.55:
            status = "moderate"
        elif final_confidence >= 0.35:
            status = "weak"
        else:
            status = "unsupported"
        
        return {
            "confidence": final_confidence,
            "status": status,
            "positive_score": avg_pos_weight,
            "negative_score": avg_neg_weight,
            "reliability_score": avg_pos_reliability,
            "has_critical_evidence": has_critical,
            "positive_evidence": positive_evidence,
            "negative_evidence": negative_evidence
        }
    
    def _check_contradictions(self, positive_evidence: List[str], negative_evidence: List[str]) -> List[Dict]:
        """Contradiction detection"""
        contradictions = []
        
        for pos in positive_evidence:
            pos_data = self._get_evidence_type_data(pos)
            counter = pos_data.get("counter_evidence", [])
            
            for neg in negative_evidence:
                if neg in counter:
                    contradictions.append({
                        "positive": pos,
                        "negative": neg,
                        "severity": "high",
                        "reason": f"{pos} contradicts {neg}"
                    })
        
        return contradictions
    
    def analyze(self, attack: str, signals: List[Dict], context: str) -> Dict[str, Any]:
        """Observation → Hypothesis → Validation → Confidence"""
        
        # 1. OBSERVATION
        observations = []
        all_evidence_types = []
        
        for signal in signals:
            evidence_texts = []
            for ev in signal.get("evidence", []):
                evidence_texts.append(ev.get("value", ""))
            
            combined_text = " ".join(evidence_texts)
            ev_types = self.evidence_typer.type_evidence(combined_text)
            all_evidence_types.extend(ev_types)
            
            observations.append({
                "signal": signal.get("id"),
                "interpretation": self._interpret_signal(signal.get("id"), combined_text),
                "evidence_types": ev_types,
                "confidence": signal.get("confidence", 0.5)
            })
        
        # 2. EVIDENCE SPLIT (Positive vs Negative)
        required = self._get_evidence_required(attack)
        negative_types = self._get_negative_evidence(attack)
        
        # Required evidence'ları kontrol et
        positive_evidence = []
        for req in required:
            req_type = req.get("type")
            if req_type in all_evidence_types:
                positive_evidence.append(req_type)
        
        # Negative evidence kontrolü
        negative_evidence = []
        for neg in negative_types:
            if neg in all_evidence_types:
                negative_evidence.append(neg)
        
        # 3. CONTRADICTION DETECTION
        contradictions = self._check_contradictions(positive_evidence, negative_evidence)
        
        # 4. CONFIDENCE CALCULATION
        confidence_result = self._calculate_confidence(positive_evidence, negative_evidence, attack)
        
        # 5. RELATIONSHIPS
        parent = self._get_parent(attack)
        implies = self._get_implies(attack)
        conflicts = self._get_conflicts(attack)
        requires = self._get_requires(attack)
        next_step = self._get_next_step(attack)
        similar_to = self._get_similar_to(attack)
        
        # 6. MECHANISM
        mechanism = self._get_mechanism(attack)
        
        return {
            "attack": attack,
            "mechanism": mechanism,
            "parent": parent,
            "parent_chain": self._build_parent_chain(attack),
            "observations": observations,
            "positive_evidence": positive_evidence,
            "negative_evidence": negative_evidence,
            "all_evidence_types": all_evidence_types,
            "contradictions": contradictions,
            "confidence": confidence_result,
            "relationships": {
                "implies": implies,
                "conflicts": conflicts,
                "requires": requires,
                "next_step": next_step,
                "similar_to": similar_to
            },
            "validation": {
                "status": confidence_result["status"],
                "confidence": confidence_result["confidence"],
                "reason": f"Positive: {len(positive_evidence)}/{len(required)}, Negative: {len(negative_evidence)}",
                "has_critical_evidence": confidence_result["has_critical_evidence"]
            }
        }
    
    def _interpret_signal(self, signal_id: str, text: str) -> str:
        interpretations = {
            "SQ_QUOTE": "SQL sorgusunda string sonlandırma tespit edildi",
            "SQ_LOGIC": "SQL mantıksal operatör tespit edildi",
            "XS_TAG": "HTML etiketi enjeksiyonu tespit edildi",
            "XS_PROTO": "JavaScript protokolü tespit edildi",
            "CI_PIPE": "Komut zincirleme operatörü tespit edildi",
            "PT_DOTDOT": "Dizin geçiş pattern'i tespit edildi",
            "JNDI_LOOKUP": "JNDI lookup pattern'i tespit edildi",
            "INTERNAL_IP": "Internal IP adresi tespit edildi",
            "METADATA_ENDPOINT": "Metadata endpoint tespit edildi",
            "TRUST_BOUNDARY": "Güven sınırı ihlali tespit edildi"
        }
        return interpretations.get(signal_id, f"{signal_id} sinyali tespit edildi")
    
    def _build_parent_chain(self, attack: str) -> List[str]:
        chain = []
        current = attack
        while current:
            chain.append(current)
            current = self._get_parent(current)
        return chain
