from myai.agents import plan
from myai.evaluation import evaluate
def test_plan_has_steps():
 p=plan("coding","write tests")
 assert len(p["steps"])>=3 and p["execution"].startswith("Plan only")
def test_unknown_domain_falls_back():
 assert plan("unknown","task")["domain"]=="research"
def test_keyword_coverage():
 e=evaluate("python code test",["python","test","missing"])
 assert e["keyword_coverage"]==2/3 and e["warning"]
def test_empty_response():
 assert not evaluate("")["nonempty"]
