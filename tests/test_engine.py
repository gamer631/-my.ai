from myai.engine import answer
def test_demo_mode_returns_response(monkeypatch):
 monkeypatch.setenv("MYAI_PROVIDER","demo")
 text,mode=answer("Explain this", "research", [],[])
 assert mode=="demo" and "DEMO mode" in text
def test_demo_includes_local_notes(monkeypatch):
 monkeypatch.setenv("MYAI_PROVIDER","demo")
 text,_=answer("question","coding",[],[{"text":"local snippet","source":"note.md"}])
 assert "local snippet" in text
