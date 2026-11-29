"""Provider adapter: demo mode without credentials, Ollama optional."""
from __future__ import annotations
import os, json, urllib.request, urllib.error
def _demo(prompt,category,docs):
 context="\n".join(f"- {d['text']}" for d in docs) or "No local documents matched."
 return (f"MyAI {category.title()} Assistant\n\nI am running in DEMO mode (no external model connected).\n\nProblem: {prompt}\n\nSuggested approach:\n1. Clarify the objective and assumptions.\n2. Break the problem into manageable steps.\n3. Check each result against evidence or tests.\n4. Identify limitations and next actions.\n\nRelevant local notes:\n{context}\n\nTo enable model inference, configure MYAI_PROVIDER=ollama and install/run Ollama with a model. This demo is not a model-generated answer.", "demo")
def answer(prompt,category,history,docs):
 provider=os.getenv("MYAI_PROVIDER","demo").lower()
 if provider!="ollama": return _demo(prompt,category,docs)
 model=os.getenv("MYAI_MODEL","qwen2.5:3b")
 url=os.getenv("OLLAMA_URL","http://localhost:11434/api/chat")
 system=f"You are MyAI, a helpful specialist in {category}. Explain uncertainty, avoid fabricating citations, use structured steps, and keep cybersecurity assistance authorized and defensive."
 doccontext="\n\nLocal document context:\n"+"\n".join(d["text"] for d in docs) if docs else ""
 messages=[{"role":"system","content":system+doccontext}]
 for item in history[-12:]:
  role=item.get("role"); content=item.get("content")
  if role in ("user","assistant") and isinstance(content,str): messages.append({"role":role,"content":content[:8000]})
 messages.append({"role":"user","content":prompt})
 payload=json.dumps({"model":model,"messages":messages,"stream":False}).encode()
 req=urllib.request.Request(url,payload,headers={"Content-Type":"application/json"})
 try:
  with urllib.request.urlopen(req,timeout=120) as response: data=json.loads(response.read())
 except (urllib.error.URLError,TimeoutError,ValueError) as exc: raise RuntimeError(f"Ollama unavailable: {exc}") from exc
 return data.get("message",{}).get("content","No response returned"),"ollama:"+model
