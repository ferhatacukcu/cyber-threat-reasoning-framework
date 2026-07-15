#!/usr/bin/env python3
# compare_pipelines.py - Compare Old vs New Pipeline

import sys
import os
import json
sys.path.insert(0, 'modules')

from modules.pipeline import Pipeline
from modules.pipeline_plugin import PluginPipeline

def compare():
    print("=" * 60)
    print("PIPELINE COMPARISON")
    print("=" * 60)
    
    text = "admin' OR '1'='1' -- <script>alert('XSS')</script>"
    
    print("\n[OLD PIPELINE]")
    old = Pipeline()
    old_result = old.process_text(text, "auto")
    if old_result:
        print(f"  Attack Type: {old_result.get('attack_type', 'Unknown')}")
        print(f"  Signals: {old_result.get('signals', [])}")
        print(f"  Confidence: {old_result.get('confidence', 'Unknown')}")
    
    print("\n[NEW PIPELINE (Plugin)]")
    new = PluginPipeline()
    new_result = new.process_text(text, "auto")
    if new_result:
        print(f"  Attack Class: {new_result.get('attack_class', 'Unknown')}")
        print(f"  Signals: {new_result.get('signals', [])}")
        graph = new_result.get('graph', {})
        print(f"  Graph Nodes: {graph.get('total_nodes', 0)}")
        print(f"  Graph Edges: {graph.get('total_edges', 0)}")
        print(f"  Explainable: Yes (with evidence and reasons)")

if __name__ == "__main__":
    compare()
