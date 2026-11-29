import json
from pathlib import Path
from myai.pipeline import validate_rows,deduplicate,generate_tasks,load_jsonl
def test_validate_rejects_missing_fields():
 _,errors=validate_rows([{"id":"x"}]); assert errors
def test_deduplicate_normalizes_case_and_spaces():
 rows=[{"category":"math","prompt":"X   Y"},{"category":"math","prompt":" x y "}]
 assert len(deduplicate(rows))==1
def test_generator_creates_rows(tmp_path):
 out=tmp_path/"tasks.jsonl"; rows=generate_tasks(24,out)
 parsed=load_jsonl(out); assert len(rows)==24==len(parsed)
 assert all("solution" in r and r["source"]=="synthetic_template" for r in parsed)
 assert {r["category"] for r in rows} <= set(json.loads(Path("config/default.json").read_text())["categories"])
def test_generator_rejects_zero(tmp_path):
 import pytest
 with pytest.raises(ValueError): generate_tasks(0,tmp_path/"x.jsonl")
def test_dedup_keeps_first_row():
 rows=[{"category":"coding","prompt":"same","id":"a"},{"category":"coding","prompt":"same","id":"b"}]
 assert deduplicate(rows)[0]["id"]=="a"
