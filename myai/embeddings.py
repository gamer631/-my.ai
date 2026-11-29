"""Ollama embedding adapter; optional and bounded."""
import os,json,urllib.request,urllib.error
def embed(texts):
 if not isinstance(texts,list) or not texts or len(texts)>32 or any(not isinstance(t,str) or len(t)>4000 for t in texts): raise ValueError("Provide 1-32 strings, each at most 4000 characters")
 base=os.getenv("OLLAMA_URL","http://localhost:11434/api/chat")
 base=base.rsplit("/api/",1)[0]+"/api/embed"
 model=os.getenv("MYAI_EMBED_MODEL","nomic-embed-text")
 payload=json.dumps({"model":model,"input":texts}).encode()
 req=urllib.request.Request(base,payload,headers={"Content-Type":"application/json"})
 try:
  with urllib.request.urlopen(req,timeout=30) as response: data=json.loads(response.read(1000000))
 except (urllib.error.URLError,TimeoutError,ValueError) as e: raise RuntimeError("Embedding model unavailable; install/configure Ollama and MYAI_EMBED_MODEL") from e
 vec=data.get("embeddings")
 if not isinstance(vec,list) or len(vec)!=len(texts): raise RuntimeError("Embedding provider returned an unexpected response")
 return vec
