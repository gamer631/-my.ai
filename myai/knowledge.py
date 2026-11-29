"""Lexical retrieval from project Markdown and user-owned private notes."""
from pathlib import Path
import re
ROOT=Path(__file__).resolve().parents[1]; STORE=ROOT/"knowledge"
def tokenize(text): return set(re.findall(r"[a-z0-9_]{2,}",text.lower()))
def search_knowledge(query,category,limit=4):
 if not STORE.exists(): return []
 q=tokenize(query); scored=[]
 for path in STORE.rglob("*.md"):
  text=path.read_text(encoding="utf-8",errors="replace")
  score=len(q & tokenize(text))
  if score: scored.append((score,path,text))
 scored.sort(key=lambda x:(-x[0],str(x[1])))
 return [{"source":str(p.relative_to(ROOT)),"text":t[:4000]} for score,p,t in scored[:limit]]
def search_notes(query,notes,limit=3):
 q=tokenize(query); ranked=[]
 for n in notes:
  text=n["title"]+" "+n["content"]; score=len(q&tokenize(text))
  if score: ranked.append((score,n))
 ranked.sort(key=lambda x:(-x[0],x[1]["id"]))
 return [{"source":"Private note: "+n["title"],"text":n["content"][:3500]} for score,n in ranked[:limit]]

def search_documents(query,documents,limit=4):
 q=tokenize(query); ranked=[]
 for d in documents:
  raw=d.get("content","")
  chunks=[raw[i:i+1800] for i in range(0,len(raw),1400)]
  for idx,chunk in enumerate(chunks):
   score=len(q&tokenize(chunk))
   if score: ranked.append((score,d,idx,chunk))
 ranked.sort(key=lambda x:(-x[0],x[1]["id"],x[2]))
 return [{"source":"Document: "+d["name"],"text":chunk[:1800]} for score,d,idx,chunk in ranked[:limit]]
