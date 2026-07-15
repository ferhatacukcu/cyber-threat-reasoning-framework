# modules/score_normalizer.py - Multi-Label Score Normalizer
import math

class ScoreNormalizer:
    @staticmethod
    def normalize_scores(scores: dict) -> dict:
        """Scores'ları normalize et - MULTI-LABEL"""
        if not scores:
            return {}
        
        values = list(scores.values())
        if not values:
            return {}
        
        # 1. Min-Max normalization (korunur)
        min_val = min(values)
        max_val = max(values)
        range_val = max_val - min_val if max_val > min_val else 1
        minmax_scores = {k: (v - min_val) / range_val for k, v in scores.items()}
        
        # 2. Sigmoid normalization (softmax yerine)
        sigmoid_scores = {}
        for k, v in scores.items():
            # Normalized score: 0-1 arası ama winner-takes-all değil
            normalized = v / (max_val + 1)  # +1 ile sıfır bölünme engeli
            sigmoid_scores[k] = min(1.0, normalized)
        
        # 3. Rank-based scores (sıralama bazlı)
        sorted_items = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        rank_scores = {}
        total = len(sorted_items)
        for idx, (k, v) in enumerate(sorted_items):
            rank_scores[k] = 1.0 - (idx / total) if total > 0 else 0
        
        return {
            "minmax": minmax_scores,
            "sigmoid": sigmoid_scores,
            "rank": rank_scores,
            "original": scores
        }
    
    @staticmethod
    def get_primary(scores: dict) -> str:
        """En yüksek skorlu attack"""
        if not scores:
            return "Unknown"
        return max(scores.items(), key=lambda x: x[1])[0]
    
    @staticmethod
    def get_confidence(scores: dict) -> float:
        """Ortalama confidence"""
        if not scores:
            return 0.0
        values = list(scores.values())
        return sum(values) / len(values) if values else 0.0
