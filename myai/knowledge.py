"""Small, offline text knowledge store with simple lexical retrieval."""
from pathlib import Path
import re
ROOT=Path(__file__).resolve().parents[1]; STORE=ROOT/"knowledge"
def tokenize(text): return set(re.findall(r"[a-z0-9_]{2,}",text.lower()))
def search_knowledge(query,category,limit=4):
 if not STORE.exists(): return []
 q=tokenize(query); scored=[]
 for path in STORE.rglob("*.md"):
  text=path.read_text(encoding="utf-8",errors="replace")
  words=tokenize(text); score=len(q & words)
  if score: scored.append((score,path,text))
 scored.sort(key=lambda x:(-x[0],str(x[1])))
 return [{"source":str(p.relative_to(ROOT)),"text":t[:4000]} for score,p,t in scored[:limit]]
