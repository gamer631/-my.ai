"""Optional CPU semantic-ish retrieval using hashed token/phrase vectors.
This is a deterministic lightweight vector baseline, not a pretrained embedding model.
"""
import math,re
STOP=set("the and for with this that from into about your have has are was were will would can could should how what when where who why use using used".split())
def tokens(text):
 return [x for x in re.findall(r"[a-z0-9_]{2,}",(text or "").lower()) if x not in STOP]
def vectorize(text):
 ts=tokens(text); features={}
 for t in ts: features["w:"+t]=features.get("w:"+t,0)+1
 for a,b in zip(ts,ts[1:]): features["p:"+a+"_"+b]=features.get("p:"+a+"_"+b,0)+.5
 norm=math.sqrt(sum(v*v for v in features.values()))
 return {k:v/norm for k,v in features.items()} if norm else {}
def cosine(a,b): return sum(v*b.get(k,0) for k,v in a.items())
def rank(query,items,limit=4):
 q=vectorize(query); ranked=[]
 if not q:return []
 for item in items:
  score=cosine(q,vectorize(item.get("text","")))
  if score>0: ranked.append((score,item))
 ranked.sort(key=lambda x:(-x[0],x[1].get("source","")))
 return [item for _,item in ranked[:limit]]
