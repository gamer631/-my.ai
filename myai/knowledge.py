"""Retrieval helpers for local knowledge and owner-scoped private content."""
from pathlib import Path
import math,re
ROOT=Path(__file__).resolve().parents[1]; STORE=ROOT/"knowledge"
STOP=set("the and for with this that from into about your have has are was were will would can could should how what when where who why use using used".split())
def tokenize(text): return set(re.findall(r"[a-z0-9_]{2,}",text.lower()))-STOP
def _rank(query,items,limit):
 q=tokenize(query)
 if not q:return []
 scored=[]
 for item in items:
  tokens=tokenize(item["text"]); overlap=q&tokens
  if overlap: scored.append((len(overlap)/(len(q)*len(tokens))**.5,item))
 scored.sort(key=lambda x:(-x[0],x[1].get("source","")))
 return [item for score,item in scored[:limit]]
def search_knowledge(query,category,limit=4):
 if not STORE.exists():return []
 items=[]
 for path in STORE.rglob("*.md"):
  text=path.read_text(encoding="utf-8",errors="replace")
  items.append({"source":str(path.relative_to(ROOT)),"text":text[:4000]})
 return _rank(query,items,limit)
def search_notes(query,notes,limit=3):
 items=[{"source":"Private note: "+n["title"],"text":n["content"][:3500]} for n in notes]
 return _rank(query,items,limit)
def search_documents(query,documents,limit=4):
 items=[]
 for d in documents:
  raw=d.get("content","")
  chunks=[raw[i:i+1800] for i in range(0,len(raw),1400)]
  for idx,chunk in enumerate(chunks):
   items.append({"source":"Document: "+d["name"]+" (chunk "+str(idx+1)+")","text":chunk[:1800]})
 return _rank(query,items,limit)
