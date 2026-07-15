#!/usr/bin/env python3
# test_all_plugins.py - Test All Plugins

import sys
import os
sys.path.insert(0, 'modules')

from modules.signal_manager import SignalManager
from modules.evidence_builder import EvidenceBuilder
from modules.graph_builder import GraphBuilder

def test_all():
    print("=" * 60)
    print("ALL PLUGINS TEST")
    print("=" * 60)
    
    sm = SignalManager()
    eb = EvidenceBuilder()
    gb = GraphBuilder()
    
    print(f"\n[PLUGINS] {len(sm.plugins)} loaded:")
    for pid, plugin in sm.plugins.items():
        print(f"  - {pid}: {plugin.name} (category: {plugin.category})")
    
    test_text = """
    admin' OR '1'='1' -- SQL injection
    <script>alert('XSS')</script> XSS
    ../../../../etc/passwd path traversal
    127.0.0.1; whoami command injection
    http://169.254.169.254/latest/meta-data/ SSRF
    eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9 JWT
    """
    
    print(f"\n[EXTRACT] Testing with mixed input...")
    signals = eb.build_signals(test_text)
    
    print(f"\n[RESULTS] {len(signals)} signals found:")
    for signal in signals:
        print(f"\n  [{signal.id}] ({signal.category})")
        print(f"    Confidence: {signal.confidence:.2f}")
        print(f"    Evidence count: {len(signal.evidence)}")
        for ev in signal.evidence[:2]:
            print(f"      - {ev.value[:30]}... ({ev.reason})")
    
    if len(signals) > 1:
        print(f"\n[GRAPH] Building explainable graph...")
        graph = gb.build_graph(signals)
        print(f"  Nodes: {graph['total_nodes']}")
        print(f"  Edges: {graph['total_edges']}")
        
        print(f"\n[GRAPH] Relations:")
        for edge in graph["edges"]:
            print(f"  {edge['source']} -> {edge['target']}")
            print(f"    Type: {edge['type']}, Reason: {edge['reason']}")

if __name__ == "__main__":
    test_all()
