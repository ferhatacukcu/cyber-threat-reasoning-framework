#!/usr/bin/env python3
# test_plugin.py - Plugin System Test (UTF-8)

import sys
import os

# UTF-8 loglama ayarı
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
sys.stderr.reconfigure(encoding='utf-8', errors='replace')

sys.path.insert(0, 'modules')

from modules.signal_manager import SignalManager
from modules.evidence_builder import EvidenceBuilder
from modules.graph_builder import GraphBuilder
from modules.pipeline_plugin import PluginPipeline

def test_plugins():
    print("=" * 60)
    print("SIGNAL PLUGIN SYSTEM TEST")
    print("=" * 60)
    
    # Test 1: Plugin Loading
    print("\n[TEST 1] Plugin Loading...")
    sm = SignalManager()
    print(f"  [OK] Loaded {len(sm.plugins)} plugins")
    print(f"  [INFO] Plugins: {list(sm.plugins.keys())}")
    
    # Test 2: Evidence Extraction
    print("\n[TEST 2] Evidence Extraction...")
    eb = EvidenceBuilder()
    
    test_texts = [
        ("SQL Injection", "admin' OR '1'='1' -- "),
        ("XSS", "<script>alert('XSS')</script>"),
        ("Command Injection", "127.0.0.1; whoami"),
        ("JWT", "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJyb2xlIjoidXNlciJ9")
    ]
    
    for name, text in test_texts:
        signals = eb.build_signals(text)
        print(f"\n  [TEST] {name}:")
        if signals:
            for signal in signals:
                print(f"    [OK] {signal.id} (confidence: {signal.confidence:.2f})")
                for ev in signal.evidence[:2]:
                    print(f"       -> {ev.value[:30]}... ({ev.reason})")
        else:
            print(f"    [SKIP] No signals found")
    
    # Test 3: Graph Builder
    print("\n[TEST 3] Explainable Graph Builder...")
    gb = GraphBuilder()
    
    text = "admin' OR '1'='1' -- <script>alert('XSS')</script>"
    signals = eb.build_signals(text)
    
    if signals:
        graph = gb.build_graph(signals)
        print(f"  [OK] Graph: {graph['total_nodes']} nodes, {graph['total_edges']} edges")
        
        print("\n  [INFO] Relations:")
        for edge in graph["edges"]:
            print(f"    {edge['source']} -> {edge['target']} (reason: {edge['reason']})")
        
        print("\n  [INFO] Explainable Output:")
        print(gb.to_explainable(graph))
    
    # Test 4: Pipeline Integration
    print("\n[TEST 4] Pipeline Integration...")
    pipeline = PluginPipeline()
    result = pipeline.process_text(
        "admin' OR '1'='1' -- SQL injection test",
        "auto"
    )
    
    if result:
        print(f"\n  [OK] Pipeline Result:")
        print(f"    Attack Class: {result.get('attack_class', 'Unknown')}")
        print(f"    Signals: {result.get('signals', [])}")
        graph = result.get('graph', {})
        print(f"    Graph Nodes: {graph.get('total_nodes', 0)}")
        print(f"    Graph Edges: {graph.get('total_edges', 0)}")

if __name__ == "__main__":
    test_plugins()
