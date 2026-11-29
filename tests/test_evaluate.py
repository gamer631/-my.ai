from myai.evaluate import evaluate
def test_evaluate(tmp_path):
 p=tmp_path/"x.jsonl"; p.write_text('{"id":"1","solution":"good answer"}\n',encoding="utf-8"); assert evaluate(p)["pass"]
