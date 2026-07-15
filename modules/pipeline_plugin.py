# modules/pipeline_plugin.py - Plugin Pipeline (FULL)
import sys
import json
import hashlib
import os
import copy
from typing import Dict, List, Any, Optional

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

from modules.signal_manager import SignalManager
from modules.evidence_builder import EvidenceBuilder
from modules.graph_builder import GraphBuilder
from modules.pipeline import Pipeline
from modules.score_normalizer import ScoreNormalizer
from modules.context_analyzer import ContextAnalyzer
from modules.attack_classifier import AttackClassifier
from modules.quality_scorer import QualityScorer
from modules.reasoning_scorer import ReasoningScorer
from modules.ai_review import AIReview
from modules.validator import Validator
from modules.primary_selector import PrimarySelector

class PluginPipeline(Pipeline):
    def __init__(self, data_dir: str = "data", use_ai: bool = True):
        super().__init__(data_dir)
        self.data_dir = data_dir
        self.use_ai = use_ai
        
        self.signal_manager = SignalManager()
        self.evidence_builder = EvidenceBuilder()
        self.graph_builder = GraphBuilder(data_dir)
        self.normalizer = ScoreNormalizer()
        self.context_analyzer = ContextAnalyzer()
        self.classifier = AttackClassifier()
        self.quality_scorer = QualityScorer()
        self.reasoning_scorer = ReasoningScorer()
        self.ai_review = AIReview(use_ai=use_ai)
        self.validator = Validator(data_dir)
        self.primary_selector = PrimarySelector()
        
        self.last_hash = None
        
        print(f"  [PLUGIN] Loaded {len(self.signal_manager.plugins)} plugins")
        print(f"  [CONTEXT] Context Analyzer aktif")
        print(f"  [AI] Review: {'AKTIF' if use_ai else 'PASIF'}")
    
    def reset(self):
        self.last_hash = None
        self.validator.reset_hash()
    
    def process_text(self, text: str, source_type: str = "auto") -> Optional[Dict]:
        self.validator.reset_hash()
        
        if source_type == "auto":
            source_type = self.source_classifier.classify(text)
            print(f"  [SOURCE] Kaynak tipi: {source_type}")
        
        print(f"\n[1] Evidence Extraction (Plugin)...")
        signals = self.evidence_builder.build_signals(text)
        signal_ids = [s.id for s in signals]
        print(f"    Bulunan sinyaller: {signal_ids}")
        
        print(f"[1.5] Context Analysis...")
        analyzed_signals = []
        skipped_count = 0
        
        for signal in signals:
            for evidence in signal.evidence:
                match_data = {
                    "id": signal.id,
                    "match": evidence.value,
                    "span": evidence.span
                }
                context_result = self.context_analyzer.analyze(text, match_data)
                
                if context_result.get("is_documentation", False):
                    skipped_count += 1
                    print(f"    [SKIP] {signal.id}: Eğitim/dokümantasyon örneği")
                else:
                    analyzed_signals.append({
                        "signal": signal,
                        "context": context_result
                    })
                    print(f"    [OK] {signal.id}: {context_result.get('context_type', 'unknown')} (conf: {context_result.get('confidence', 0):.2f})")
        
        print(f"\n[SUMMARY] Context Analysis:")
        print(f"    Valid signals: {len(analyzed_signals)}")
        print(f"    Skipped (FP): {skipped_count}")
        
        if not analyzed_signals:
            return self._create_fallback_entry(text, source_type, "no_signals")
        
        # DEDUPLICATE
        signal_map = {}
        for item in analyzed_signals:
            signal = item["signal"]
            if signal.id not in signal_map:
                signal_map[signal.id] = copy.deepcopy(signal)
            else:
                existing = signal_map[signal.id]
                existing.evidence.extend(copy.deepcopy(signal.evidence))
                existing.frequency = getattr(existing, 'frequency', 1) + 1
        
        validated_signals = list(signal_map.values())
        
        print(f"\n[DEDUP] Unique signals: {len(validated_signals)} (from {len(analyzed_signals)})")
        
        # Signal Reduction
        print(f"\n[2] Signal Reduction (Multi-label)...")
        signal_dicts = [{"id": s.id, "weight": s.weight, "category": s.category} for s in validated_signals]
        attack_result = self.signal_reducer.get_attack_classes(signal_dicts)
        
        # SCORES NORMALIZATION
        normalized = self.normalizer.normalize_scores(attack_result['scores'])
        attack_result['scores_minmax'] = normalized['minmax']
        attack_result['scores_sigmoid'] = normalized['sigmoid']
        attack_result['scores_rank'] = normalized['rank']
        
        # Multi-Attack Classification
        print(f"\n[3] Multi-Attack Classification...")
        multi_result = self.classifier.classify(
            attack_result['classes'],
            attack_result['scores_sigmoid'],
            threshold=0.3
        )
        
        print(f"    Attack classes: {multi_result['primary_attacks']}")
        print(f"    Multi-attack: {multi_result['is_multi']}")
        
        # GRAPH BUILDER (Full)
        print(f"\n[4] Full Graph Builder...")
        graph = self.graph_builder.build_graph(
            validated_signals, 
            multi_result['primary_attacks'],
            {},
            text
        )
        print(f"    Nodes: {graph['total_nodes']}")
        print(f"    Edges: {graph['total_edges']}")
        print(f"    Node types: {graph.get('node_types_used', [])}")
        print(f"    Observations: {graph.get('observations', 0)}")
        print(f"    Hypotheses: {graph.get('hypotheses', 0)}")
        print(f"    Mechanisms: {graph.get('mechanisms', 0)}")
        print(f"    Root Causes: {graph.get('root_causes', 0)}")
        print(f"    Flow Stages: {graph.get('flow_stages', 0)}")
        print(f"    Flow: {graph.get('flow_sequence', [])}")
        
        # VALIDATOR
        print(f"\n[5] Validator (Doğrulama)...")
        entry_for_validation = {
            "attack_classes": multi_result['primary_attacks'],
            "graph": graph,
            "input": text,
            "attack_scores_sigmoid": attack_result['scores_sigmoid']
        }
        valid, msg = self.validator.validate(entry_for_validation, self.last_hash)
        if not valid:
            print(f"    [FAIL] {msg}")
            return self._create_fallback_entry(text, source_type, msg)
        
        print(f"    [OK] {msg}")
        
        validation_results = entry_for_validation.get("validation_results", {})
        for attack, result in validation_results.items():
            status = result.get("status", "unknown")
            conf = result.get("confidence", 0)
            runtime = result.get("runtime_evidence", 0)
            print(f"    {attack}: {status} (conf: {conf:.2f}, runtime: {runtime})")
        
        # GRAPH GÜNCELLE
        print(f"\n[6] Graph Update...")
        graph = self.graph_builder.build_graph(
            validated_signals, 
            multi_result['primary_attacks'],
            validation_results,
            text
        )
        print(f"    Updated Nodes: {graph['total_nodes']}")
        print(f"    Updated Edges: {graph['total_edges']}")
        
        # PRIMARY ATTACK
        print(f"\n[7] Primary Attack Selection...")
        primary, primary_score = self.primary_selector.select(
            multi_result['primary_attacks'],
            attack_result['scores_sigmoid'],
            validation_results
        )
        print(f"    Primary: {primary} ({primary_score:.3f})")
        
        # QUALITY SCORE
        print(f"\n[8] Quality Scoring...")
        context_summary = {
            "total_analyzed": len(analyzed_signals),
            "skipped_fp": skipped_count,
            "confirmed": sum(1 for item in analyzed_signals if item["context"].get("is_runtime", False)),
            "attempts": sum(1 for item in analyzed_signals if not item["context"].get("is_runtime", False))
        }
        
        entry_for_quality = {
            "attack_classes": multi_result['primary_attacks'],
            "graph": graph,
            "context_analysis": context_summary,
            "validation_results": validation_results,
            "ai_validated": self.use_ai
        }
        quality_result = self.quality_scorer.calculate(entry_for_quality)
        
        print(f"    Quality Score: {quality_result['quality_score']:.1f}")
        print(f"    Quality Class: {quality_result['quality_class']}")
        
        # REASONING SCORE
        print(f"\n[9] Reasoning Scoring...")
        reasoning_result = self.reasoning_scorer.calculate(entry_for_quality)
        print(f"    Reasoning Score: {reasoning_result['reasoning_score']:.1f}")
        
        # FINAL ENTRY
        entry = {
            "context": text[:200],
            "input": text,
            "attack_classes": multi_result['primary_attacks'],
            "is_multi_attack": multi_result['is_multi'],
            "primary_attack": primary,
            "primary_confidence": primary_score,
            "top_attack": primary,
            "top_score": primary_score,
            "attack_levels": multi_result['attack_levels'],
            "all_attacks": multi_result['all_attacks'],
            "all_scores": multi_result['all_scores'],
            "attack_scores_raw": attack_result['scores'],
            "attack_scores_sigmoid": attack_result['scores_sigmoid'],
            "attack_scores_minmax": attack_result['scores_minmax'],
            "attack_scores_rank": attack_result['scores_rank'],
            "attack_match_counts": attack_result.get('match_counts', {}),
            "validation_results": validation_results,
            "graph": graph,
            "context_analysis": context_summary,
            "quality_score": quality_result['quality_score'],
            "quality_class": quality_result['quality_class'],
            "quality_breakdown": quality_result['breakdown'],
            "reasoning_score": reasoning_result['reasoning_score'],
            "reasoning_breakdown": reasoning_result['breakdown'],
            "source_type": source_type,
            "metadata": {
                "total_signals": len(validated_signals),
                "total_edges": graph['total_edges'],
                "node_types": graph.get('node_types_used', []),
                "observations": graph.get('observations', 0),
                "hypotheses": graph.get('hypotheses', 0),
                "mechanisms": graph.get('mechanisms', 0),
                "root_causes": graph.get('root_causes', 0),
                "flow_stages": graph.get('flow_stages', 0),
                "flow_sequence": graph.get('flow_sequence', []),
                "causal_chain_steps": len(graph.get('causal_chain', []))
            }
        }
        
        # AI Review
        if self.use_ai:
            print(f"\n[10] AI Review...")
            entry = self.ai_review.review(entry)
        
        # Hash
        entry["hash"] = hashlib.sha256(json.dumps(entry, sort_keys=True).encode()).hexdigest()
        self.last_hash = entry["hash"]
        entry["prev_hash"] = self.last_hash
        
        return entry
    
    def _create_fallback_entry(self, text: str, source_type: str, reason: str) -> Dict:
        entry = {
            "context": text[:200],
            "input": text,
            "attack_classes": [],
            "is_multi_attack": False,
            "primary_attack": "Unknown",
            "primary_confidence": 0.0,
            "top_attack": "Unknown",
            "top_score": 0.0,
            "attack_levels": {},
            "all_attacks": [],
            "all_scores": {},
            "attack_scores_raw": {},
            "attack_scores_sigmoid": {},
            "attack_scores_minmax": {},
            "attack_scores_rank": {},
            "attack_match_counts": {},
            "validation_results": {},
            "graph": {"nodes": [], "edges": [], "total_nodes": 0, "total_edges": 0, "observations": 0, "hypotheses": 0, "mechanisms": 0, "root_causes": 0, "flow_stages": 0, "flow_sequence": [], "causal_chain": []},
            "context_analysis": {"total_analyzed": 0, "skipped_fp": 0, "confirmed": 0, "attempts": 0},
            "quality_score": 0,
            "quality_class": "poor",
            "quality_breakdown": [],
            "reasoning_score": 0,
            "reasoning_breakdown": [],
            "source_type": source_type,
            "metadata": {"total_signals": 0, "total_edges": 0, "node_types": [], "observations": 0, "hypotheses": 0, "mechanisms": 0, "root_causes": 0, "flow_stages": 0, "flow_sequence": [], "causal_chain_steps": 0},
            "hash": hashlib.sha256(json.dumps({"fallback": reason}).encode()).hexdigest(),
            "prev_hash": self.last_hash
        }
        return entry
