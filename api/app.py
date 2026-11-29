"""MyAI API MVP. Safe-by-default demo mode; real model is optional."""
from __future__ import annotations
import os, re, logging
from pathlib import Path
from typing import Literal
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from myai.engine import answer
from myai.knowledge import search_knowledge
logging.basicConfig(level=logging.INFO)
app=FastAPI(title="MyAI",version="0.2.0",description="Specialist problem-solving assistant")
app.add_middleware(CORSMiddleware,allow_origins=os.getenv("MYAI_CORS_ORIGINS","http://localhost:5173,http://127.0.0.1:5173").split(","),allow_methods=["GET","POST"],allow_headers=["*"])
class ChatRequest(BaseModel):
 message:str=Field(min_length=1,max_length=12000)
 category:Literal["auto","coding","mathematics","science","research","business","cybersecurity","logic","writing"]="auto"
 history:list[dict]=Field(default_factory=list,max_length=20)
class ChatResponse(BaseModel):
 answer:str
 category:str
 mode:str
 sources:list[str]=[]
@app.get("/health")
def health(): return {"status":"ok","version":"0.2.0"}
@app.get("/domains")
def domains(): return {"domains":["coding","mathematics","science","research","business","cybersecurity","logic","writing"]}
@app.post("/chat",response_model=ChatResponse)
def chat(req:ChatRequest):
 msg=req.message.strip()
 if not msg: raise HTTPException(400,"Message cannot be blank")
 category=detect(msg) if req.category=="auto" else req.category
 docs=search_knowledge(msg,category)
 try: result,mode=answer(msg,category,req.history,docs)
 except Exception: logging.exception("chat request failed"); raise HTTPException(503,"AI provider failed. Try demo mode or check provider configuration.")
 return ChatResponse(answer=result,category=category,mode=mode,sources=[d["source"] for d in docs])
def detect(msg):
 text=msg.lower()
 rules=[("cybersecurity",r"\b(cve|vulnerab|security|pentest|xss|sql injection|csrf|owasp)\b"),("coding",r"\b(code|python|javascript|program|debug|compiler|api|function|bug)\b"),("mathematics",r"\b(math|equation|calculate|algebra|geometry|integral|derivative|probability)\b"),("science",r"\b(science|physics|chemistry|biology|experiment|molecule|energy)\b"),("business",r"\b(business|startup|market|revenue|customer|pricing|profit)\b"),("research",r"\b(research|paper|study|citation|sources|evidence)\b")]
 for category,pattern in rules:
  if re.search(pattern,text): return category
 return "research"
