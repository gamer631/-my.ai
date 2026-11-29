from myai.engine import stream_answer
def test_stream_demo_chunks(monkeypatch):
 monkeypatch.setenv("MYAI_PROVIDER","demo")
 chunks=list(stream_answer("hello","research",[],[]))
 assert chunks and "".join(chunks).startswith("MyAI Research Assistant")
