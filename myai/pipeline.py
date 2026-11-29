"""Offline, reproducible starter dataset pipeline for MyAI."""
from __future__ import annotations
import json, logging, random, hashlib
from pathlib import Path
logger = logging.getLogger(__name__)
ROOT = Path(__file__).resolve().parents[1]
CONFIG = json.loads((ROOT / "config/default.json").read_text(encoding="utf-8"))
TEMPLATES = [
 ("mathematics", "easy", "What is {a} + {b}?", "Add the two values: {a} + {b} = {answer}."),
 ("mathematics", "medium", "A product costs {a} units and is discounted by {b}%. What is its new price?", "Discount = {a} × {b}/100. New price = {answer} units."),
 ("logic", "easy", "If all {noun} are objects and this is a {noun}, what follows?", "Given the premise, this instance is an object."),
 ("coding", "easy", "Write pseudocode to find the larger of {a} and {b}.", "Compare both values; return {answer}, the larger value."),
 ("science", "easy", "Why does ice melt in a warm room?", "Heat flows from the surroundings into the ice. When sufficient energy is absorbed, it melts."),
 ("research", "medium", "Give a research plan for investigating {topic}.", "Define the question, search credible sources, compare evidence and limitations, then synthesize findings on {topic}."),
 ("business", "medium", "Suggest a low-cost way to validate a business idea involving {topic}.", "Interview potential customers, test a landing page, measure intent and costs, and iterate on {topic} before scaling."),
 ("cybersecurity", "medium", "List defensive checks for a web app handling {topic}.", "In an authorized test environment, check access control, input validation, secure configuration, logging, and dependency risks related to {topic}."),
 ("writing", "easy", "Explain {topic} in two sentences.", "{topic} is an important concept. Understanding it helps people make better-informed decisions."),
]
def write_jsonl(path: Path, rows):
 path.parent.mkdir(parents=True, exist_ok=True)
 with path.open("w", encoding="utf-8") as f:
  for row in rows: f.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")
def load_jsonl(path: Path):
 rows=[]
 with path.open(encoding="utf-8") as f:
  for line_no,line in enumerate(f,1):
   if not line.strip(): continue
   try: rows.append(json.loads(line))
   except json.JSONDecodeError as e: raise ValueError(f"Invalid JSON line {line_no}: {e}") from e
 return rows
def generate_tasks(count: int, out: Path):
 if count < 1: raise ValueError("count must be positive")
 rng=random.Random(CONFIG["seed"]); rows=[]
 for i in range(count):
  category,difficulty,template,answer_template=rng.choice(TEMPLATES)
  a,b=rng.randint(2,50),rng.randint(2,20)
  topic=rng.choice(["photosynthesis", "algorithms", "inflation", "electricity", "customer discovery", "secure authentication"])
  noun=rng.choice(["stone", "tree", "book"])
  answer=a+b if " + " in template else round(a-a*b/100,2) if "discount" in template else a if "larger" in template and a>b else b if "larger" in template else ""
  prompt=template.format(a=a,b=b,topic=topic,noun=noun,answer=answer)
  solution=answer_template.format(a=a,b=b,topic=topic,noun=noun,answer=answer)
  rows.append({"id":f"gen-{i:06d}","category":category,"difficulty":difficulty,"prompt":prompt,"solution":solution,"source":"synthetic_template","dataset_version":CONFIG["dataset_version"]})
 write_jsonl(out,rows); logger.info("Generated %d rows at %s",len(rows),out); return rows
def validate_rows(rows):
 valid=[]; errors=[]; required=("id","category","difficulty","prompt","solution")
 for i,row in enumerate(rows):
  if not isinstance(row,dict): errors.append(f"row {i}: expected object"); continue
  missing=[k for k in required if not isinstance(row.get(k),str) or not row[k].strip()]
  if missing: errors.append(f"row {i}: missing or blank fields {missing}"); continue
  if len(row["solution"].strip()) < CONFIG["min_answer_chars"]: errors.append(f"row {i}: solution too short"); continue
  valid.append(row)
 return valid,errors
def _prompt_key(row):
 return hashlib.sha256((row["category"].strip().casefold()+"|"+" ".join(row["prompt"].split()).casefold()).encode()).hexdigest()
def deduplicate(rows):
 seen=set(); result=[]
 for row in rows:
  key=_prompt_key(row)
  if key not in seen: seen.add(key); result.append(row)
 return result
def prepare_dataset(input_path: Path):
 rows=load_jsonl(input_path); rows,errors=validate_rows(rows)
 if errors: logger.warning("Rows rejected: %s",errors[:30])
 rows=deduplicate(rows)
 benchmark_path=ROOT/"data/benchmark/human_test.jsonl"
 benchmark=load_jsonl(benchmark_path) if benchmark_path.exists() else []
 bench_keys={_prompt_key(r) for r in benchmark if isinstance(r,dict) and r.get("category") and r.get("prompt")}
 rows=[r for r in rows if _prompt_key(r) not in bench_keys and r["id"] not in {b.get("id") for b in benchmark}]
 rng=random.Random(CONFIG["seed"]); rng.shuffle(rows)
 s=CONFIG["split"]
 if abs(sum(s.values())-1.0)>1e-9: raise ValueError("split fractions must sum to 1")
 n=len(rows); nt=int(n*s["train"]); nv=int(n*s["validation"])
 buckets={"train":rows[:nt],"validation":rows[nt:nt+nv],"test":rows[nt+nv:]}
 out=ROOT/"data/processed"/CONFIG["dataset_version"]; out.mkdir(parents=True,exist_ok=True)
 for name,items in buckets.items(): write_jsonl(out/f"{name}.jsonl",items)
 manifest={"version":CONFIG["dataset_version"],"seed":CONFIG["seed"],"source":str(input_path),"input_count":len(load_jsonl(input_path)),"accepted_after_validation_dedup_leakage_filter":len(rows),"splits":{k:len(v) for k,v in buckets.items()},"validation_errors":errors,"benchmark_excluded":len(bench_keys),"config":CONFIG}
 (out/"metadata.json").write_text(json.dumps(manifest,indent=2,sort_keys=True),encoding="utf-8")
 hashes={name:hashlib.sha256((out/f"{name}.jsonl").read_bytes()).hexdigest() for name in buckets}
 (out/"checksums.json").write_text(json.dumps(hashes,indent=2,sort_keys=True),encoding="utf-8")
 return manifest
def verify_outputs():
 out=ROOT/"data/processed"/CONFIG["dataset_version"]
 if not out.exists(): raise FileNotFoundError(f"Dataset missing: {out}. Run prepare first.")
 all_rows=[]
 for name in ("train","validation","test"):
  path=out/f"{name}.jsonl"; rows=load_jsonl(path); valid,errors=validate_rows(rows)
  if errors or len(valid)!=len(rows): raise ValueError(f"{name} validation failed: {errors}")
  all_rows.extend(rows)
 ids=[r["id"] for r in all_rows]
 if len(ids)!=len(set(ids)): raise ValueError("ID overlap across splits")
 benchmark=ROOT/"data/benchmark/human_test.jsonl"
 if benchmark.exists():
  b=load_jsonl(benchmark); ids_set=set(ids); keys={_prompt_key(r) for r in all_rows}
  if any(r.get("id") in ids_set or _prompt_key(r) in keys for r in b): raise ValueError("Benchmark prompt or ID leakage detected")
 checks=json.loads((out/"checksums.json").read_text(encoding="utf-8"))
 for name,digest in checks.items():
  actual=hashlib.sha256((out/f"{name}.jsonl").read_bytes()).hexdigest()
  if digest!=actual: raise ValueError(f"Checksum mismatch: {name}")
 logger.info("Verification succeeded: %s",out); return True
