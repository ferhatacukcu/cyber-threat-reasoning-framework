# modules/epistemic_calibrator.py - Dinamik epistemic kalibrasyon

import json
import math
import os

class EpistemicCalibrator:
    def __init__(self, weights_path="data/signal_weights.json", calibration_path="data/confidence_calibration.json"):
        with open(weights_path, "r", encoding="utf-8") as f:
            self.signal_weights = json.load(f)
        
        with open(calibration_path, "r", encoding="utf-8") as f:
            self.calibration = json.load(f)
    
    def calculate_entropy(self, signals):
        """Shannon entropy hesapla"""
        if not signals:
            return 1.0
        
        weights = [self.signal_weights.get(s, 0.5) for s in signals]
        total = sum(weights)
        if total == 0:
            return 1.0
        
        probs = [w / total for w in weights]
        entropy = -sum(p * math.log2(p) for p in probs if p > 0)
        max_entropy = math.log2(len(signals)) if len(signals) > 1 else 1.0
        
        return min(entropy / max_entropy, 1.0) if max_entropy > 0 else 1.0
    
    def calibrate_confidence(self, entry):
        """Confidence'i kalibre et"""
        signals = entry.get("signals", [])
        entropy = self.calculate_entropy(signals)
        
        # Mevcut confidence
        current_conf = entry.get("confidence", "medium")
        levels = self.calibration["levels"]
        base_weight = levels.get(current_conf, levels["medium"])["weight"]
        
        # Entropy ile kalibrasyon
        entropy_weight = self.calibration["entropy_weight"]
        signal_weight = self.calibration["signal_weight"]
        
        # Confidence score hesapla
        confidence_score = (base_weight * signal_weight) + ((1 - entropy) * entropy_weight)
        
        # Level belirle
        if confidence_score >= levels["high"]["threshold"]:
            entry["confidence"] = "high"
        elif confidence_score >= levels["medium"]["threshold"]:
            entry["confidence"] = "medium"
        else:
            entry["confidence"] = "low"
        
        entry["confidence_score"] = round(confidence_score, 3)
        entry["entropy_score"] = round(entropy, 3)
        
        return entry

if __name__ == "__main__":
    calibrator = EpistemicCalibrator()
    
    test_entries = [
        {"signals": ["SQ_QUOTE", "SQ_LOGIC"], "confidence": "high"},
        {"signals": ["XS_TAG"], "confidence": "medium"},
        {"signals": ["SQ_QUOTE", "TRUST_BOUNDARY", "STATE_ANOMALY"], "confidence": "low"}
    ]
    
    for entry in test_entries:
        result = calibrator.calibrate_confidence(entry)
        print(f"Signals: {result['signals']} -> {result['confidence']} ({result['confidence_score']})")
