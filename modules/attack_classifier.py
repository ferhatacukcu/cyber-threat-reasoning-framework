# modules/attack_classifier.py - Multi-Attack Classifier
class AttackClassifier:
    @staticmethod
    def classify(classes: list, scores: dict, threshold: float = 0.3) -> dict:
        """Multi-attack sınıflandırma"""
        # 1. Tüm attack'leri score'a göre sırala
        sorted_attacks = sorted(
            [(k, v) for k, v in scores.items()],
            key=lambda x: x[1],
            reverse=True
        )
        
        # 2. Threshold üzerindekileri al
        primary_attacks = [
            attack for attack, score in sorted_attacks
            if score >= threshold
        ]
        
        # 3. En yüksek skorlu attack (primary)
        top_attack = sorted_attacks[0][0] if sorted_attacks else None
        top_score = sorted_attacks[0][1] if sorted_attacks else 0.0
        
        # 4. Multi-attack kontrolü
        is_multi = len(primary_attacks) > 1
        
        # 5. Attack seviyeleri
        levels = {}
        for attack, score in sorted_attacks:
            if score >= 0.7:
                levels[attack] = "high"
            elif score >= 0.4:
                levels[attack] = "medium"
            elif score >= 0.2:
                levels[attack] = "low"
            else:
                levels[attack] = "indicator"
        
        return {
            "primary_attacks": primary_attacks,  # Çoklu
            "top_attack": top_attack,            # En yüksek skorlu
            "top_score": top_score,
            "is_multi": is_multi,
            "attack_levels": levels,
            "all_attacks": [a for a, _ in sorted_attacks],
            "all_scores": dict(sorted_attacks)
        }
