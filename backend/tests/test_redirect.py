import redirect_resolver

def test_loop_blocked(monkeypatch):
    def fake_get(url, **kw):
        class R:
            status_code = 302
            is_redirect = True
            headers = {"Location": url}
            def close(self):
                pass
        return R()
    monkeypatch.setattr("requests.get", fake_get)
    r = redirect_resolver.resolve_redirects("http://example.com")
    assert r["error"] is not None

def test_localhost_blocked():
    r = redirect_resolver.resolve_redirects("http://127.0.0.1/")
    assert r["error"] is not None
