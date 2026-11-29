import json
from pathlib import Path
from myai.pipeline import validate_rows,deduplicate,generate_tasks
def test_validate_rejects_missing_fields():
    _,errors=validate_rows([{"id":"x"}]); assert errors
def test_deduplicate_prompt_case():
    rows=[{"category":"math","prompt":"X"},{"category":"math","prompt":" x "}]
    assert len(deduplicate(rows))==1
def test_generator_creates_jsonl(tmp_path):
    out=tmp_path/"tasks.jsonl"; generate_tasks(5,out)
    rows=[json.loads(x) for x in out.read_text().splitlines()]
    assert len(rows)==5 and all("solution" in r for r in rows)
