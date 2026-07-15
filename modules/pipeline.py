# pipeline.py - Ana pipeline (Tüm modüller entegre - SON HAL)

import json
import hashlib
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from signal_extractor import SignalExtractor
from signal_validator import SignalValidator
from mechanism_classifier import MechanismClassifier
from hypothesis_tree import HypothesisTree
from epistemic_entropy import EpistemicEntropy
from validator import Validator
from error_collector import ErrorCollector
from source_classifier import SourceClassifier
from ollama_client import OllamaClient
from label_normalizer import LabelNormalizer
from graph_standardizer import GraphStandardizer
from epistemic_calibrator import EpistemicCalibrator
from signal_reducer import SignalReducer
from confidence_recalibrator import ConfidenceRecalibrator

class Pipeline:
    def __init__(self, data_dir="data"):
        self.signal_extractor = SignalExtractor(data_dir)
        self.signal_validator = SignalValidator(data_dir)
        self.classifier = MechanismClassifier()
        self.hypothesis_tree = HypothesisTree()
        self.epistemic_entropy = EpistemicEntropy()
        self.validator = Validator(data_dir)
        self.error_collector = ErrorCollector()
        self.source_classifier = SourceClassifier()
        self.ollama_client = OllamaClient()
        self.label_normalizer = LabelNormalizer()
        self.graph_standardizer = GraphStandardizer()
        self.epistemic_calibrator = EpistemicCalibrator()
        self.signal_reducer = SignalReducer()
        self.confidence_calculator = ConfidenceRecalibrator()
        self.last_hash = None
        self.data_dir = data_dir
        
        # Ontoloji'den flow template'leri oku
        ontology_path = os.path.join(data_dir, "ontology.json")
        if os.path.exists(ontology_path):
            with open(ontology_path, "r", encoding="utf-8") as f:
                self.ontology = json.load(f)
            print(f"  [INFO] ontology.json yuklendi")
        else:
            self.ontology = {"attack_classes": {}}
        
        # Flow templates (fallback)
        self.flow_templates = {
            "SQLi": ["input", "parser", "sql_engine", "db", "response"],
            "XSS": ["input", "html_encoder", "dom", "browser", "render"],
            "Path_Traversal": ["input", "path_join", "file_system", "read", "output"],
            "Command_Injection": ["input", "shell_parser", "os", "command", "output"],
            "Log4j": ["input", "logger", "jndi_lookup", "ldap", "rce"],
            "Auth_Bypass": ["input", "auth_check", "token_parser", "role", "access"],
            "Unknown": ["input", "unknown", "output"]
        }
    
    def get_flow_trace(self, attack_type):
        """Attack type'a göre flow trace döndür"""
        if attack_type in self.flow_templates:
            return self.flow_templates[attack_type]
        
        # Ontoloji'den kontrol et
        if attack_type in self.ontology.get("attack_classes", {}):
            return self.ontology["attack_classes"][attack_type].get("flow_template", ["input", "unknown", "output"])
        
        return ["input", "unknown", "output"]
    
    def process_text(self, text, source_type="auto"):
        if source_type == "auto":
            source_type = self.source_classifier.classify(text)
            print(f"  [SOURCE] Kaynak tipi: {source_type}")
        
        print(f"\n[1] Signal Extraction...")
        signals_raw = self.signal_extractor.extract(text)
        signal_ids = [s["id"] for s in signals_raw]
        print(f"    Ham sinyaller: {signal_ids}")
        
        print(f"[2] Signal Validation...")
        validated_signals = []
        for signal in signals_raw:
            signal_id = signal["id"]
            result = self.signal_validator.validate_signal(signal_id, text)
            if result["valid"]:
                validated_signals.append(signal)
                print(f"    [OK] {signal_id}")
            else:
                print(f"    [REJECT] {signal_id}: {result['reason']}")
        
        print(f"\n[SUMMARY] Signal Validation:")
        print(f"    Valid: {len(validated_signals)}")
        print(f"    Rejected: {len(signals_raw) - len(validated_signals)}")
        
        if not validated_signals:
            return self._create_fallback_entry(text, source_type, "no_signals")
        
        # Signal Reduction (YENİ)
        print(f"\n[2.5] Signal Reduction...")
        reduced_signals = self.signal_reducer.reduce_signals(validated_signals)
        attack_class = self.signal_reducer.get_attack_class(validated_signals)
        print(f"    Attack class: {attack_class}")
        print(f"    Reduced signals: {reduced_signals}")
        
        if source_type == "documentation" and len(validated_signals) > 3:
            print(f"  [FILTER] Döküman tespit edildi, sinyal sayısı azaltiliyor...")
            validated_signals = sorted(validated_signals, key=lambda x: x["weight"], reverse=True)[:3]
            print(f"    Kalan sinyaller: {[s['id'] for s in validated_signals]}")
        
        print(f"\n[3] Signal Enrichment (AI)...")
        for signal in validated_signals:
            signal_id = signal["id"]
            mech = signal.get("mechanism", "unknown")
            enriched = self.ollama_client.enrich_signal(text, signal_id, mech)
            if enriched and "hata" not in enriched.lower():
                signal["description"] = enriched
                print(f"    [ENRICH] {signal_id}: {enriched[:60]}...")
            else:
                print(f"    [SKIP] {signal_id}: AI cevap vermedi")
        
        print(f"\n[4] Mechanism Classification (ENSEMBLE)...")
        mech_result = self.classifier.classify(text, validated_signals)
        reasoning_type = mech_result["reasoning_type"]
        print(f"    Reasoning type: {reasoning_type}")
        print(f"    Confidence: {mech_result.get('confidence', '?')}")
        print(f"    Source: {mech_result.get('source', 'unknown')}")
        print(f"    Vote count: {mech_result.get('vote_count', {})}")
        
        print(f"\n[5] Flow Trace...")
        flow_trace = self.get_flow_trace(attack_class)
        print(f"    Flow trace: {flow_trace}")
        
        print(f"\n[6] Hypothesis Tree Generation...")
        hypothesis_tree = self.hypothesis_tree.generate_tree(validated_signals, reasoning_type, text)
        print(f"    Root confidence: {hypothesis_tree['root']['confidence']}")
        print(f"    Sub-causes: {len(hypothesis_tree['root']['sub_causes'])}")
        print(f"    Edges: {len(hypothesis_tree.get('edges', []))} adet")
        
        if len(validated_signals) > 3:
            print(f"\n[6.5] Dynamic Graph Generation (AI)...")
            signal_ids_str = [s["id"] for s in validated_signals]
            dynamic_edges = self.ollama_client.generate_causal_graph(text, signal_ids_str)
            if dynamic_edges:
                print(f"    [GRAPH] AI üretti: {len(dynamic_edges)} adet edge")
                hypothesis_tree["edges"] = dynamic_edges
            else:
                print(f"    [GRAPH] AI edge üretmedi")
        
        print(f"\n[7] Epistemic Entropy...")
        epistemic = self.epistemic_entropy.get_epistemic_state(validated_signals, reasoning_type)
        print(f"    State: {epistemic['state']}")
        print(f"    Combined entropy: {epistemic['combined_entropy']}")
        
        # ============ ENTRY OLUŞTUR ============
        entry = {
            "context": text[:200],
            "input": text,
            "output_observation": "Pipeline tarafindan islendi",
            "fix_suggestion": "",
            "signals": [s["id"] for s in validated_signals],
            "flow_trace": flow_trace,
            "reasoning_type": reasoning_type,
            "reasoning_source": mech_result.get("source", "unknown"),
            "hypothesis_tree": hypothesis_tree,
            "epistemic_state": epistemic["state"],
            "epistemic_scores": {
                "signal_entropy": epistemic["signal_entropy"],
                "conflict_entropy": epistemic["conflict_entropy"],
                "mechanism_uncertainty": epistemic["mechanism_uncertainty"],
                "combined_entropy": epistemic["combined_entropy"]
            },
            "source_type": source_type,
            "graph_confidence": hypothesis_tree["root"]["confidence"],
            "ensemble_votes": mech_result.get("vote_count", {})
        }
        
        # ============ LABEL NORMALİZASYONU ============
        entry = self.label_normalizer.add_ground_truth(entry)
        print(f"    [LABEL] Attack type: {entry['attack_type']}")
        print(f"    [LABEL] Expected reasoning: {entry['expected_reasoning']}")
        
        # ============ GRAPH STANDARDİZASYONU ============
        nodes = []
        for cause in hypothesis_tree["root"].get("sub_causes", []):
            nodes.append({
                "id": cause["signal"],
                "type": "signal",
                "mechanism": cause.get("mechanism", "unknown"),
                "strength": cause.get("strength", 0.5),
                "description": cause.get("description", "")
            })
        
        tree_edges = hypothesis_tree.get("edges", [])
        all_node_ids = set()
        for cause in hypothesis_tree["root"].get("sub_causes", []):
            all_node_ids.add(cause["signal"])
        for edge in tree_edges:
            all_node_ids.add(edge["source"])
            all_node_ids.add(edge["target"])
        
        sub_causes = hypothesis_tree["root"].get("sub_causes", [])
        cause_map = {c["signal"]: c for c in sub_causes}
        
        for node_id in all_node_ids:
            if node_id not in [n["id"] for n in nodes]:
                if node_id in cause_map:
                    c = cause_map[node_id]
                    nodes.append({
                        "id": node_id,
                        "type": "signal",
                        "mechanism": c.get("mechanism", "unknown"),
                        "strength": c.get("strength", 0.5),
                        "description": c.get("description", "")
                    })
                else:
                    nodes.append({
                        "id": node_id,
                        "type": "abstract_concept",
                        "mechanism": "unknown",
                        "strength": 0.0,
                        "description": f"Abstract Cause: {node_id}"
                    })
        
        entry["reasoning_graph"] = {
            "nodes": nodes,
            "edges": tree_edges
        }
        entry = self.graph_standardizer.standardize_graph(entry)
        
        # ============ CONFIDENCE (YENİ FORMÜL) ============
        signal_ids_str = [s["id"] for s in validated_signals]
        graph_consistency = entry.get("graph_confidence", 0.8)
        confidence_score, confidence_level = self.confidence_calculator.calculate_confidence(
            signal_ids_str, epistemic["state"], graph_consistency
        )
        entry["confidence"] = confidence_level
        entry["confidence_score"] = confidence_score
        print(f"    [CALIB] Confidence: {confidence_level} ({confidence_score})")
        
        # ============ HASH ZİNCİRİ ============
        entry["hash"] = hashlib.sha256(json.dumps(entry, sort_keys=True).encode()).hexdigest()
        entry["prev_hash"] = self.last_hash
        
        print(f"\n[8] Validator...")
        valid, msg = self.validator.validate(entry, self.last_hash)
        if not valid:
            print(f"    [FAIL] {msg}")
            return self._create_fallback_entry(text, source_type, msg)
        
        print(f"    [OK] Validasyon basarili")
        self.last_hash = entry["hash"]
        return entry
    
    def _create_fallback_entry(self, text, source_type, reason):
        entry = {
            "context": text[:200],
            "input": text,
            "output_observation": f"Fallback: {reason}",
            "fix_suggestion": "Manuel inceleme gerekli",
            "signals": [],
            "flow_trace": ["input", "unknown", "output"],
            "reasoning_type": "unknown",
            "reasoning_source": "fallback",
            "confidence": "low",
            "confidence_score": 0.0,
            "hypothesis_tree": {"root": {"mechanism": "unknown", "confidence": 0.0, "sub_causes": []}, "edges": []},
            "reasoning_graph": {"nodes": [], "edges": []},
            "epistemic_state": "insufficient",
            "epistemic_scores": {"signal_entropy": 1.0, "conflict_entropy": 0.0, "mechanism_uncertainty": 1.0, "combined_entropy": 1.0},
            "source_type": source_type,
            "graph_confidence": 0.0,
            "ensemble_votes": {},
            "attack_type": "Unknown",
            "expected_reasoning": "unknown"
        }
        entry["hash"] = hashlib.sha256(json.dumps(entry, sort_keys=True).encode()).hexdigest()
        entry["prev_hash"] = self.last_hash
        self.last_hash = entry["hash"]
        return entry

if __name__ == "__main__":
    p = Pipeline()
    test = ("' OR '1'='1 yazinca tum kullanicilar listelendi", "auto")
    entry = p.process_text(test[0], test[1])
    if entry:
        print(f"\n=== SONUC ===")
        print(f"Reasoning: {entry['reasoning_type']}")
        print(f"Attack Type: {entry.get('attack_type', '?')}")
        print(f"Confidence: {entry.get('confidence', '?')} ({entry.get('confidence_score', '?')})")
        print(f"Flow Trace: {entry['flow_trace']}")
        print(f"Nodes: {len(entry.get('reasoning_graph', {}).get('nodes', []))} adet")
        print(f"Edges: {len(entry.get('reasoning_graph', {}).get('edges', []))} adet")
