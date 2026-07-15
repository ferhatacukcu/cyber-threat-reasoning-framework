# tests/test_signal_extractor.py
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from modules.signal_extractor import SignalExtractor

def test_sql_injection():
    ext = SignalExtractor()
    signals = ext.extract("' OR '1'='1")
    assert any(s["id"] == "SQ_QUOTE" for s in signals)
    assert any(s["id"] == "SQ_LOGIC" for s in signals)
    print("[OK] SQL injection test passed")

def test_xss():
    ext = SignalExtractor()
    signals = ext.extract("<script>alert(1)</script>")
    assert any(s["id"] == "XS_TAG" for s in signals)
    print("[OK] XSS test passed")

if __name__ == "__main__":
    test_sql_injection()
    test_xss()
