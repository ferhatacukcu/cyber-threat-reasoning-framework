# modules/primary_selector.py - Primary Attack Selector (DOĞRU)
from typing import Dict, List, Tuple

class PrimarySelector:
    def __init__(self):
        self.parent_map = {
            "Blind_SQLi": "SQLi",
            "DOM_XSS": "XSS",
            "Union_SQLi": "SQLi",
            "Boolean_SQLi": "SQLi"
        }
    
    def select(self, attack_classes: List[str], scores: Dict[str, float], 
               validation: Dict = None) -> Tuple[str, float]:
        """Primary attack - EN YÜKSEK SKOR"""
        if not attack_classes or not scores:
            return "Unknown", 0.0
        
        # Sadece attack_classes içindekileri filtrele
        filtered = {k: v for k, v in scores.items() if k in attack_classes}
        if not filtered:
            return attack_classes[0] if attack_classes else "Unknown", 0.5
        
        # EN YÜKSEK SKORU SEÇ
        best = max(filtered.items(), key=lambda x: x[1])
        primary = best[0]
        primary_score = best[1]
        
        # Alt tür ise parent'a çevir (ama skoru koru)
        parent = self.parent_map.get(primary, primary)
        
        # Validation'dan gelen confidence ile karşılaştır
        if validation and parent in validation:
            val_conf = validation[parent].get("confidence", 0)
            if val_conf > primary_score:
                primary_score = val_conf
        
        return parent, round(primary_score, 3)
