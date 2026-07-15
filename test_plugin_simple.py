# test_plugin_simple.py - Plugin System Test (No Unicode)
import sys
import os
sys.path.insert(0, 'modules')

from modules.signal_manager import SignalManager
from modules.evidence_builder import EvidenceBuilder
from modules.graph_builder import GraphBuilder

def test_plugins():
    print("=" * 60)
    print("SIGNAL PLUGIN SYSTEM TEST")
    print("=" * 60)
    
    print("\n[TEST 1] Plugin Loading...")
    sm = SignalManager()
    print(f"  Loaded {len(sm.plugins)} plugins")
    print(f"  Plugins: {list(sm.plugins.keys())}")
    
    print("\n[TEST 2] Evidence Extraction...")
    eb = EvidenceBuilder()
    
    test_texts = [
        ("SQL Injection", "admin' OR '1'='1' -- "),
        ("XSS", "<script>alert('XSS')</script>"),
        ("Command Injection", "127.0.0.1; whoami"),
        ("JWT", "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9")
    ]
    
    for name, text in test_texts:
        signals = eb.build_signals(text)
        print(f"\n  {name}:")
        if signals:
            for signal in signals:
                print(f"    {signal.id} (conf: {signal.confidence:.2f})")
                for ev in signal.evidence[:2]:
                    print(f"       -> {ev.value[:30]}... ({ev.reason})")
        else:
            print(f"    No signals found")
    
    print("\n[TEST 3] Graph Builder...")
    gb = GraphBuilder()
    
    text = "admin' OR '1'='1' -- <script>alert('XSS')</script>"
    signals = eb.build_signals(text)
    
    if signals:
        graph = gb.build_graph(signals)
        print(f"  Graph: {graph['total_nodes']} nodes, {graph['total_edges']} edges")
        
        print("\n  Relations:")
        for edge in graph["edges"]:
            print(f"    {edge['source']} -> {edge['target']} (reason: {edge['reason']})")
        
        print("\n  Explainable Output:")
        print(gb.to_explainable(graph))

if __name__ == "__main__":
    test_plugins()
