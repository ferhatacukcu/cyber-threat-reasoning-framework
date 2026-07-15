# modules/evidence_builder.py - Deduplicated Evidence Builder
from typing import List, Dict, Any
from collections import Counter
from modules.signal_plugin import Evidence, Signal
from modules.signal_manager import SignalManager

class EvidenceBuilder:
    def __init__(self):
        self.signal_manager = SignalManager()
    
    def build_signals(self, text: str) -> List[Signal]:
        signals = self.signal_manager.extract_all(text)
        
        # Her signal için evidence deduplicate
        for signal in signals:
            signal.evidence = self._deduplicate_evidence(signal.evidence)
        
        return signals
    
    def _deduplicate_evidence(self, evidences: List[Evidence]) -> List[Evidence]:
        """Evidence'ları unique yap ve frekans ekle"""
        # Value-based deduplication
        seen = {}
        for ev in evidences:
            key = (ev.signal_id, ev.value, ev.reason)
            if key not in seen:
                # Frequency attribute ekle
                ev.frequency = 1
                seen[key] = ev
            else:
                seen[key].frequency += 1
        
        return list(seen.values())
    
    def to_dict(self, signal: Signal) -> Dict[str, Any]:
        return {
            "id": signal.id,
            "name": signal.name,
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
                for e in signal.evidence
            ],
            "total_evidence": len(signal.evidence),
            "unique_evidence": len(set(e.value for e in signal.evidence))
        }
