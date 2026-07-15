# modules/signals/data_driven.py - Data-driven Signal Plugin Factory
import json
import os
import re
from typing import List, Dict, Any, Optional
from modules.signal_plugin import SignalPlugin, Signal, Evidence

class DataDrivenSignalPlugin(SignalPlugin):
    """signal_library.json'dan beslenen plugin"""
    
    def __init__(self, signal_config: Dict[str, Any], data_dir: str = "data"):
        self.id = signal_config.get("id")
        self.name = self.id
        self.category = "unknown"
        self.weight = signal_config.get("weight", 0.5)
        self.priority = 50
        self.patterns = []
        self.mechanism_affinity = signal_config.get("mechanism_affinity", [])
        self.attack_affinity = signal_config.get("attack_affinity", [])
        self.data_dir = data_dir
        self._config_source = f"{data_dir}/signal_library.json"
        
        # Regex pattern'ini al
        regex = signal_config.get("regex", "")
        if regex:
            self.patterns.append({
                "regex": regex,
                "reason": self.id.lower(),
                "confidence": self.weight
            })
        
        # Ontology'den kategori al
        self._load_ontology()
    
    def _load_ontology(self):
        """ontology.json'dan kategori al"""
        ontology_path = os.path.join(self.data_dir, "ontology.json")
        if os.path.exists(ontology_path):
            try:
                with open(ontology_path, 'r', encoding='utf-8') as f:
                    ontology = json.load(f)
                    for attack_id, attack in ontology.get("attack_classes", {}).items():
                        if self.id in attack.get("signals", []):
                            self.category = attack_id.lower()
                            self.flow_template = attack.get("flow_template", [])
                            break
            except:
                pass
    
    def extract(self, text: str) -> List[Evidence]:
        evidences = []
        for pattern_info in self.patterns:
            pattern = pattern_info.get("regex", "")
            reason = pattern_info.get("reason", "unknown")
            confidence = pattern_info.get("confidence", self.weight)
            
            try:
                for match in re.finditer(pattern, text, re.IGNORECASE | re.DOTALL):
                    evidences.append(
                        Evidence(
                            signal_id=self.id,
                            value=match.group(0)[:100],
                            span=match.span(),
                            reason=reason,
                            confidence=confidence
                        )
                    )
            except:
                pass
        return evidences
    
    def build_signal(self, text: str) -> Optional[Signal]:
        evidences = self.extract(text)
        if not evidences:
            return None
        
        return Signal(
            id=self.id,
            name=self.id,
            category=self.category if self.category else "unknown",
            confidence=min(1.0, sum(e.confidence for e in evidences) / len(evidences)),
            weight=self.weight,
            evidence=evidences,
            description=f"{self.id} sinyali tespit edildi",
            config_source=self._config_source
        )

class DataDrivenPluginFactory:
    """Data-driven plugin factory"""
    
    def __init__(self, data_dir: str = "data"):
        self.data_dir = data_dir
        self.signal_library = None
        self._load_library()
    
    def _load_library(self):
        """signal_library.json'u yükle"""
        library_path = os.path.join(self.data_dir, "signal_library.json")
        if os.path.exists(library_path):
            try:
                with open(library_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.signal_library = data.get("signals", [])
            except:
                self.signal_library = []
    
    def create_plugins(self) -> List[DataDrivenSignalPlugin]:
        """Tüm plugin'leri oluştur"""
        if not self.signal_library:
            return []
        
        plugins = []
        for config in self.signal_library:
            plugin = DataDrivenSignalPlugin(config, self.data_dir)
            plugins.append(plugin)
        
        return plugins
