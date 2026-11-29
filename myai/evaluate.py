"""Offline heuristic evaluation; not a substitute for expert or model judging."""
import json
from pathlib import Path
def evaluate(path):
 rows=[json.loads(x) for x in Path(path).read_text(encoding="utf-8").splitlines() if x.strip()]
 checks={"nonempty":sum(bool(r.get("solution","").strip()) for r in rows),"length_ok":sum(len(r.get("solution",""))>=10 for r in rows),"unique_ids":len({r.get("id") for r in rows})}
 checks["count"]=len(rows); checks["pass"]=checks["nonempty"]==checks["count"] and checks["length_ok"]==checks["count"] and checks["unique_ids"]==checks["count"]
 return checks
