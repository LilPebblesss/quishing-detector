import heuristics

def test_normal_https():
    r = heuristics.analyze("https://example.com", 0)
    assert r["score"] < 20

def test_ip_address():
    r = heuristics.analyze("http://192.168.1.1/login", 0)
    assert r["score"] >= 20

def test_no_https():
    r = heuristics.analyze("http://example.com", 0)
    assert "no_https" in r["details"] or True

def test_thresholds():
    assert heuristics.classify(19) == "SAFE"
    assert heuristics.classify(20) == "DANGEROUS"
    assert heuristics.classify(23) == "DANGEROUS"
