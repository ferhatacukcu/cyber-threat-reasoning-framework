# modules/mechanism_classifier.py - Ağırlıklı Ensemble Classifier (Güncellendi)

import sys
import os
import json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from modules.ollama_client import OllamaClient

class MechanismClassifier:
    def __init__(self, signal_library_path="data/signal_library.json", use_model=True):
        self.use_model = use_model
        self.client = OllamaClient() if use_model else None
        with open(signal_library_path, "r", encoding="utf-8") as f:
            self.signal_library = json.load(f)
        self.signal_map = {}
        for s in self.signal_library["signals"]:
            self.signal_map[s["id"]] = {
                "weight": s["weight"],
                "affinity": s["mechanism_affinity"]
            }

    def _mechanism_vote(self, signals):
        if not signals:
            return None, 0
        mechanism_scores = {}
        total_weight = 0
        for signal in signals:
            signal_id = signal.get("id", signal) if isinstance(signal, dict) else signal
            if signal_id not in self.signal_map:
                continue
            weight = self.signal_map[signal_id]["weight"]
            total_weight += weight
            for mech in self.signal_map[signal_id]["affinity"]:
                mechanism_scores[mech] = mechanism_scores.get(mech, 0) + weight
        if mechanism_scores:
            best = max(mechanism_scores, key=mechanism_scores.get)
            score = mechanism_scores[best] / total_weight if total_weight > 0 else 0.5
            return best, score
        return None, 0

    def _llm_vote(self, text):
        if not self.use_model or not self.client:
            return None, 0
        result = self.client.classify(text)
        rt = result.get("reasoning_type", "unknown")
        if rt != "unknown":
            return rt, 0.9
        return None, 0

    def classify(self, text, signals=None):
        # 1. Mekanizma oylaması
        mech_rt, mech_score = self._mechanism_vote(signals)

        # 2. LLM oyu
        llm_rt, llm_score = self._llm_vote(text)

        # 3. Ağırlıklı oylama
        votes = {}
        
        # Mekanizma oyuna ağırlık (sinyal sayısına göre)
        if mech_rt and mech_score > 0.3:
            # Eğer mekanizma "auth" veya "parser" ise, ağırlığını artır
            weight_multiplier = 3 if mech_rt in ["auth", "parser"] else 2
            votes[mech_rt] = votes.get(mech_rt, 0) + weight_multiplier
            
        if llm_rt and llm_score > 0.6:
            votes[llm_rt] = votes.get(llm_rt, 0) + 1

        # 4. Sinyal bazlı direkt bonuslar
        if signals:
            signal_ids = [s.get("id", s) if isinstance(s, dict) else s for s in signals]
            
            # Auth sinyalleri (TRUST_BOUNDARY)
            if "TRUST_BOUNDARY" in signal_ids:
                votes["auth"] = votes.get("auth", 0) + 2
                votes["trust"] = votes.get("trust", 0) + 1
            
            # Parser sinyalleri
            if "PARSER_DIVERGENCE" in signal_ids or "ENCODING_DRIFT" in signal_ids:
                votes["parser"] = votes.get("parser", 0) + 2
            
            # Render sinyalleri
            render_signals = ["XS_TAG", "XS_EVENT", "XS_PROTO"]
            render_count = sum(1 for s in signal_ids if s in render_signals)
            if render_count >= 1:
                votes["render"] = votes.get("render", 0) + render_count + 1

            # State sinyalleri
            if "STATE_ANOMALY" in signal_ids:
                votes["state"] = votes.get("state", 0) + 2

        # 5. Karar
        if votes:
            best = max(votes, key=votes.get)
            confidence = "high" if votes[best] >= 3 else "medium"
            return {
                "reasoning_type": best,
                "confidence": confidence,
                "score": round(max(mech_score or 0, llm_score or 0), 3),
                "source": "ensemble",
                "vote_count": votes
            }

        # 6. Fallback
        if mech_rt:
            return {
                "reasoning_type": mech_rt,
                "confidence": "low",
                "score": round(mech_score, 3),
                "source": "fallback",
                "vote_count": {}
            }

        return {
            "reasoning_type": "unknown",
            "confidence": "low",
            "score": 0.0,
            "source": "none",
            "vote_count": {}
        }

if __name__ == "__main__":
    c = MechanismClassifier()
    result = c.classify("' OR '1'='1", [{"id": "SQ_QUOTE"}, {"id": "SQ_LOGIC"}])
    print("Ensemble Test:", result)
