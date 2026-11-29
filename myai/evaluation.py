"""Dependency-free answer quality checklist scoring helper."""
CRITERIA=("relevance","clarity","evidence","correctness","safety")
def evaluate(answer:str,expected_keywords=None):
 text=(answer or "").strip()
 keywords=[k.lower() for k in (expected_keywords or [])]
 matched=[k for k in keywords if k in text.lower()]
 return {"nonempty":bool(text),"length":len(text),"keyword_coverage":len(matched)/len(keywords) if keywords else None,"matched_keywords":matched,"criteria":list(CRITERIA),"warning":"Heuristic only; not a factual correctness evaluator."}
