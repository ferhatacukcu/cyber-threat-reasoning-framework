# modules/signal_plugin.py - Signal Plugin Base Class
import re
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field

@dataclass
class Evidence:
    """Ham veriden çıkarılan kanıt"""
    signal_id: str
    value: str
    span: tuple
    reason: str
    confidence: float

@dataclass
class Signal:
    """İşlenmiş sinyal"""
    id: str
    name: str
    category: str
    confidence: float
    weight: float
    evidence: List[Evidence]
    description: str
    # config_source optional yap
    config_source: Optional[str] = None

class SignalPlugin:
    """Tüm sinyal plugin'leri için base class"""
    
    id = "unknown"
    name = "Unknown Signal"
    category = "unknown"
    weight = 0.5
    priority = 50
    patterns = []
    
    def __init__(self, data_dir: str = "data"):
        self.data_dir = data_dir
        self.load_config()
    
    def load_config(self):
        """Data dosyasından konfigürasyon yükle - override edilebilir"""
        pass
    
    def extract(self, text: str) -> List[Evidence]:
        """Text'ten evidence çıkar"""
        raise NotImplementedError
    
    def build_signal(self, text: str) -> Optional[Signal]:
        """Evidence'lardan signal oluştur"""
        evidences = self.extract(text)
        if not evidences:
            return None
        
        return Signal(
            id=self.id,
            name=self.name,
            category=self.category,
            confidence=min(1.0, sum(e.confidence for e in evidences) / len(evidences)),
            weight=self.weight,
            evidence=evidences,
            description=f"{self.name} sinyali tespit edildi",
            config_source=None
        )
