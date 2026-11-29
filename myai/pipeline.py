import json, logging, random, hashlib
from pathlib import Path
from datetime import datetime, timezone
logger=logging.getLogger(__name__)
ROOT=Path(__file__).resolve().parents[1]
CONFIG=json.loads((ROOT/"config/default.json").read_text(encoding="utf-8"))
SEEDS=[
("math","easy","What is {a} + {b}?","Compute {a} + {b}.","{a}+{b}={answer}."),
("math","medium","A price of {a} is discounted by {b} percent. What is the new price?","Calculate the discount and subtract it from the original price.","Discount={a}*{b}/100; new price={a}-discount={answer}."),
("logic","easy","If all {noun} are objects and this is a {noun}, what follows?","Apply the stated universal rule to the instance.","It follows that this instance is an object."),
("coding","easy","Write pseudocode to find the larger of {a} and {b}.","Compare the two values and return the greater one.","if a>b return a; otherwise return b."),
("science","easy","Why does ice melt in a warm room?","Heat flows from the warmer surroundings into the ice.","The ice absorbs heat, raising its temperature and melting when conditions reach its melting point."),
("writing","easy","Give a clear two-sentence explanation of {topic}.","Define the concept and explain one practical relevance.","{topic} is a useful concept. Understanding it helps people reason about related situations.")
]
def _write_jsonl(path,rows):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("w",encoding="utf-8") as f:
        for row in rows: f.write(json.dumps(row,ensure_ascii=False)+"\n")
def generate_tasks(count:int,out:Path):
    if count<1: raise ValueError("count must be positive")
    rng=random.Random(CONFIG["seed"]); rows=[]
    for i in range(count):
        cat,diff,q,t,a=rng.choice(SEEDS)
        x,y=rng.randint(2,50),rng.randint(2,20); noun=rng.choice(["stone","tree","book"]); topic=rng.choice(["photosynthesis","algorithms","inflation","electricity"])
        answer=x+y
        if "discount" in q: answer=round(x-x*y/100,2)
        prompt=q.format(a=x,b=y,noun=noun,topic=topic)
        solution=a.format(a=x,b=y,noun=noun,topic=topic,answer=answer)
        rows.append({"id":f"gen-{i:06d}","category":cat,"difficulty":diff,"prompt":prompt,"solution":solution,"source":"synthetic_template","created_at":datetime.now(timezone.utc).isoformat()})
    _write_jsonl(out,rows); logger.info("Generated %d tasks: %s",len(rows),out); return rows
def load_jsonl(path):
    rows=[]
    with path.open(encoding="utf-8") as f:
        for line_no,line in enumerate(f,1):
            if line.strip():
                try: rows.append(json.loads(line))
                except json.JSONDecodeError as e: raise ValueError(f"Invalid JSON line {line_no}: {e}") from e
    return rows
def validate_rows(rows):
    valid=[]; errors=[]
    required=("id","category","difficulty","prompt","solution")
    for i,r in enumerate(rows):
        if not isinstance(r,dict): errors.append(f"row {i}: expected object"); continue
        missing=[k for k in required if not r.get(k)]
        if missing: errors.append(f"row {i}: missing {missing}"); continue
        if len(r["solution"])<CONFIG["min_answer_chars"]: errors.append(f"row {i}: solution too short"); continue
        valid.append(r)
    return valid,errors
def deduplicate(rows):
    seen=set(); unique=[]
    for r in rows:
        key=hashlib.sha256((r["category"].lower()+"|"+r["prompt"].strip().lower()).encode()).hexdigest()
        if key not in seen: seen.add(key); unique.append(r)
    return unique
def prepare_dataset(input_path:Path):
    rows=load_jsonl(input_path); rows,errors=validate_rows(rows)
    if errors: logger.warning("Validation warnings: %s",errors[:20])
    rows=deduplicate(rows); rng=random.Random(CONFIG["seed"]); rng.shuffle(rows)
    split=CONFIG["split"]; n=len(rows); ntrain=int(n*split["train"]); nval=int(n*split["validation"])
    buckets={"train":rows[:ntrain],"validation":rows[ntrain:ntrain+nval],"test":rows[ntrain+nval:]}
    out=ROOT/"data"/"processed"/CONFIG["dataset_version"]; out.mkdir(parents=True,exist_ok=True)
    for name,items in buckets.items(): _write_jsonl(out/f"{name}.jsonl",items)
    meta={"version":CONFIG["dataset_version"],"seed":CONFIG["seed"],"source":str(input_path),"total":n,"splits":{k:len(v) for k,v in buckets.items()},"validation_errors":errors,"created_at":datetime.now(timezone.utc).isoformat()}
    (out/"metadata.json").write_text(json.dumps(meta,indent=2),encoding="utf-8")
    logger.info("Dataset prepared at %s",out); return meta
def verify_outputs():
    version=CONFIG["dataset_version"]; path=ROOT/"data"/"processed"/version
    if not path.exists(): raise FileNotFoundError(f"Dataset missing: {path}. Run prepare first.")
    for name in ("train","validation","test"):
        p=path/f"{name}.jsonl"; rows=load_jsonl(p); valid,errors=validate_rows(rows)
        if errors or len(valid)!=len(rows): raise ValueError(f"{name} failed validation: {errors}")
    benchmark=ROOT/"data"/"benchmark"/"human_test.jsonl"
    if benchmark.exists():
        train_ids={r["id"] for name in ("train","validation","test") for r in load_jsonl(path/f"{name}.jsonl")}
        if any(r["id"] in train_ids for r in load_jsonl(benchmark)): raise ValueError("Benchmark leakage: matching IDs")
    logger.info("Verification passed for %s",path); return True
