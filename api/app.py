"""MyAI API with account auth, chats, private notes and feedback."""
from __future__ import annotations
import os,re,logging,time
from typing import Literal
from fastapi import FastAPI,HTTPException,Depends,Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer,HTTPAuthorizationCredentials
from pydantic import BaseModel,Field
from myai.engine import answer,stream_answer
from myai.knowledge import search_knowledge,search_notes,search_documents,persistent_search
from myai import db,auth
from myai.tools import arithmetic
from myai.agents import plan as make_plan
from myai.evaluation import evaluate
from myai.research import search as web_search
logging.basicConfig(level=logging.INFO)
app=FastAPI(title="MyAI",version="0.4.0",description="Specialist problem solving assistant")
app.add_middleware(CORSMiddleware,allow_origins=os.getenv("MYAI_CORS_ORIGINS","http://localhost:5173,http://127.0.0.1:5173").split(","),allow_methods=["GET","POST","DELETE"],allow_headers=["Authorization","Content-Type"])
bearer=HTTPBearer(auto_error=False)
_requests_by_ip={}
@app.middleware("http")
async def rate_limit(request:Request,call_next):
 ip=request.client.host if request.client else "unknown"
 now=time.time(); previous=[t for t in _requests_by_ip.get(ip,[]) if now-t<60]
 if len(previous)>=120:
  from fastapi.responses import JSONResponse
  return JSONResponse({"detail":"Rate limit exceeded"},status_code=429)
 previous.append(now); _requests_by_ip[ip]=previous
 return await call_next(request)
@app.on_event("startup")
def startup():
 if os.getenv("MYAI_ENV","development").lower()=="production":
  secret=os.getenv("MYAI_SECRET","")
  if len(secret)<32 or secret=="development-only-change-this-secret":
   raise RuntimeError("Production requires MYAI_SECRET of at least 32 characters")
 db.init_db()
def current_user(credentials:HTTPAuthorizationCredentials|None=Depends(bearer)):
 if not credentials: raise HTTPException(401,"Bearer token required")
 payload=auth.read_token_payload(credentials.credentials)
 if not payload or db.token_revoked(payload.get("jti")): raise HTTPException(401,"Invalid or revoked token")
 return payload["uid"]
class AuthReq(BaseModel):
 username:str=Field(min_length=3,max_length=32,pattern=r"^[a-zA-Z0-9_.-]+$")
 password:str=Field(min_length=10,max_length=128)
class ChatRequest(BaseModel):
 message:str=Field(min_length=1,max_length=12000)
 category:Literal["auto","coding","mathematics","science","research","business","cybersecurity","logic","writing"]="auto"
 history:list[dict]=Field(default_factory=list,max_length=12)
 conversation_id:int|None=None
class Feedback(BaseModel):
 message_id:int
 rating:Literal[1,-1]
 note:str=Field(default="",max_length=1000)
class NoteReq(BaseModel):
 title:str=Field(min_length=1,max_length=160)
 content:str=Field(min_length=1,max_length=50000)
@app.post("/agents/plan")
def agent_plan(req:dict,uid:int=Depends(current_user)):
 task=req.get("task")
 domain=req.get("domain","research")
 if not isinstance(task,str) or not task.strip() or len(task)>12000: raise HTTPException(400,"task must be a non-empty string under 12000 characters")
 return make_plan(domain,task.strip())
@app.post("/tools/evaluate")
def evaluate_answer(req:dict,uid:int=Depends(current_user)):
 answer_text=req.get("answer")
 keywords=req.get("keywords",[])
 if not isinstance(answer_text,str) or not isinstance(keywords,list) or not all(isinstance(k,str) for k in keywords): raise HTTPException(400,"answer string and keyword list required")
 return evaluate(answer_text,keywords[:50])
@app.post("/research/search")
def research_search(req:dict,uid:int=Depends(current_user)):
 query=req.get("query")
 if not isinstance(query,str): raise HTTPException(400,"query string required")
 try: return {"results":web_search(query)}
 except RuntimeError as e: raise HTTPException(503,str(e))
 except ValueError as e: raise HTTPException(400,str(e))
 except Exception: logging.exception("research provider error"); raise HTTPException(502,"Search provider request failed")
@app.post("/tools/embeddings")
def embedding_tool(req:dict,uid:int=Depends(current_user)):
 texts=req.get("texts")
 if not isinstance(texts,list): raise HTTPException(400,"texts list required")
 try:
  from myai.embeddings import embed
  return {"vectors":embed(texts)}
 except ValueError as e: raise HTTPException(400,str(e))
 except RuntimeError as e: raise HTTPException(503,str(e))
@app.get("/health")
def health(): return {"status":"ok","version":"0.4.0"}
@app.get("/domains")
def domains(): return {"domains":["coding","mathematics","science","research","business","cybersecurity","logic","writing"]}
@app.post("/register")
def register(req:AuthReq):
 if os.getenv("MYAI_DISABLE_REGISTER","false").lower()=="true": raise HTTPException(403,"Registration disabled")
 try:
  with db.connect() as c: cur=c.execute("INSERT INTO users(username,password_hash) VALUES(?,?)",(req.username.lower(),auth.hash_password(req.password))); uid=cur.lastrowid
 except Exception: raise HTTPException(409,"Username already exists")
 return {"token":auth.token(uid),"user":{"id":uid,"username":req.username.lower()}}
@app.post("/login")
def login(req:AuthReq):
 with db.connect() as c: row=c.execute("SELECT id,password_hash FROM users WHERE username=?",(req.username.lower(),)).fetchone()
 if not row or not auth.verify_password(req.password,row["password_hash"]): raise HTTPException(401,"Invalid credentials")
 return {"token":auth.token(row["id"]),"user":{"id":row["id"],"username":req.username.lower()}}
@app.post("/logout")
def logout(credentials:HTTPAuthorizationCredentials|None=Depends(bearer)):
 if not credentials: raise HTTPException(401,"Bearer token required")
 payload=auth.read_token_payload(credentials.credentials)
 if not payload: raise HTTPException(401,"Invalid token")
 db.revoke_token(payload.get("jti"),payload.get("exp",0))
 return {"status":"logged out"}
@app.post("/chat/stream")
def chat_stream(req:ChatRequest,uid:int=Depends(current_user)):
 from fastapi.responses import StreamingResponse
 import json
 msg=req.message.strip()
 if not msg: raise HTTPException(400,"Message cannot be blank")
 cid=req.conversation_id
 if cid is not None and not db.owned(cid,uid): raise HTTPException(404,"Conversation not found")
 if cid is None: cid=db.new_conversation(uid,msg[:100])
 db.add_message(cid,"user",msg)
 category=detect(msg) if req.category=="auto" else req.category
 docs=search_knowledge(msg,category)+search_notes(msg,db.get_notes(uid))+search_documents(msg,db.get_documents(uid))+persistent_search(msg,uid)
 stored=db.get_messages(cid)
 history=[m for m in stored[:-1] if m.get("role") in ("user","assistant") and isinstance(m.get("content"),str)][-12:]
 history=[{"role":m["role"],"content":m["content"][:4000]} for m in history]
 def generate():
  collected=[]
  try:
   for chunk in stream_answer(msg,category,history,docs):
    collected.append(chunk);yield "data: "+json.dumps({"chunk":chunk})+"\n\n"
   full="".join(collected)
   if full:db.add_message(cid,"assistant",full)
   yield "data: "+json.dumps({"done":True,"conversation_id":cid,"category":category,"mode":os.getenv("MYAI_PROVIDER","demo")})+"\n\n"
  except Exception:
   logging.exception("streaming chat failed")
   yield "data: "+json.dumps({"error":"AI provider failed during streaming"})+"\n\n"
 return StreamingResponse(generate(),media_type="text/event-stream",headers={"Cache-Control":"no-cache","X-Accel-Buffering":"no"})
@app.get("/conversations")
def conversations(uid:int=Depends(current_user)): return db.get_conversations(uid)
@app.get("/conversations/{cid}")
def conversation(cid:int,uid:int=Depends(current_user)):
 if not db.owned(cid,uid): raise HTTPException(404,"Conversation not found")
 return db.get_messages(cid)
@app.post("/chat")
def chat(req:ChatRequest,uid:int=Depends(current_user)):
 msg=req.message.strip()
 if not msg: raise HTTPException(400,"Message cannot be blank")
 cid=req.conversation_id
 if cid is not None and not db.owned(cid,uid): raise HTTPException(404,"Conversation not found")
 if cid is None: cid=db.new_conversation(uid,msg[:100])
 db.add_message(cid,"user",msg)
 category=detect(msg) if req.category=="auto" else req.category
 docs=search_knowledge(msg,category)+search_notes(msg,db.get_notes(uid))+search_documents(msg,db.get_documents(uid))
 # Rebuild context from persisted owner-bound messages; never trust client-supplied history.
 stored=db.get_messages(cid)
 history=[m for m in stored[:-1] if m.get("role") in ("user","assistant") and isinstance(m.get("content"),str)]
 history=history[-12:]
 history=[{"role":m["role"],"content":m["content"][:4000]} for m in history]
 try: result,mode=answer(msg,category,history,docs)
 except Exception: logging.exception("chat request failed"); raise HTTPException(503,"AI provider failed. Check model configuration.")
 mid=db.add_message(cid,"assistant",result)
 return {"answer":result,"category":category,"mode":mode,"sources":[d["source"] for d in docs],"conversation_id":cid,"message_id":mid}
@app.post("/knowledge/index")\ndef index_private_knowledge(uid:int=Depends(current_user)):\n db.clear_knowledge_index(uid)\n chunks=[]\n for n in db.get_notes(uid):\n  raw=n["content"]; pieces=[raw[i:i+1800] for i in range(0,len(raw),1400)] or [""]\n  db.replace_knowledge_chunks(uid,"note",n["id"],n["title"],pieces); chunks.extend(pieces)\n for d in db.get_documents(uid):\n  raw=d["content"]; pieces=[raw[i:i+1800] for i in range(0,len(raw),1400)] or [""]\n  db.replace_knowledge_chunks(uid,"document",d["id"],d["name"],pieces); chunks.extend(pieces)\n return {"indexed_chunks":len(chunks),"status":"indexed"}\n\n@app.get("/notes")
def notes(uid:int=Depends(current_user)): return db.list_notes(uid)
@app.post("/notes")
def create_note(req:NoteReq,uid:int=Depends(current_user)):
 nid=db.add_note(uid,req.title,req.content); return {"id":nid,"title":req.title}
@app.delete("/notes/{nid}")
def remove_note(nid:int,uid:int=Depends(current_user)):
 if not db.delete_note(uid,nid): raise HTTPException(404,"Note not found")
 return {"status":"deleted"}
@app.post("/feedback")
def feedback(req:Feedback,uid:int=Depends(current_user)):
 with db.connect() as c:
  row=c.execute("SELECT m.id FROM messages m JOIN conversations co ON m.conversation_id=co.id WHERE m.id=? AND co.user_id=? AND m.role='assistant'",(req.message_id,uid)).fetchone()
  if not row: raise HTTPException(404,"Message not found")
  c.execute("INSERT INTO feedback(message_id,rating,note) VALUES(?,?,?)",(req.message_id,req.rating,req.note))
 return {"status":"saved"}
@app.post("/tools/arithmetic")
def calc(req:dict,uid:int=Depends(current_user)):
 expr=req.get("expression")
 if not isinstance(expr,str): raise HTTPException(400,"expression string required")
 try: return {"result":arithmetic(expr)}
 except Exception as e: raise HTTPException(400,str(e))
def detect(msg):
 t=msg.lower()
 rules=[("cybersecurity",r"\b(cve|vulnerab|security|pentest|xss|sql injection|csrf|owasp)\b"),("coding",r"\b(code|python|javascript|program|debug|api|function|bug)\b"),("mathematics",r"\b(math|equation|calculate|algebra|geometry|integral|derivative|probability)\b"),("science",r"\b(science|physics|chemistry|biology|experiment|molecule|energy)\b"),("business",r"\b(business|startup|market|revenue|customer|pricing|profit)\b"),("research",r"\b(research|paper|study|citation|sources|evidence)\b")]
 for c,p in rules:
  if re.search(p,t): return c
 return "research"

@app.get("/documents")
def documents(uid:int=Depends(current_user)): return db.list_documents(uid)
@app.post("/documents")
async def upload_document(request:Request,uid:int=Depends(current_user)):
 name=request.headers.get("x-file-name","document.txt")
 name=name.rsplit("/",1)[-1].rsplit("\\",1)[-1]
 ext=name.lower().rsplit(".",1)[-1] if "." in name else ""
 if ext not in ("txt","md","pdf","docx"): raise HTTPException(415,"Supported formats: TXT, Markdown, PDF and DOCX")
 raw=await request.body()
 if len(raw)>2000000: raise HTTPException(413,"Document limit is 2 MB")
 try:
  if ext in ("txt","md"): content=raw.decode("utf-8-sig")
  elif ext=="pdf":
   from pypdf import PdfReader
   import io
   reader=PdfReader(io.BytesIO(raw))
   if len(reader.pages)>30: raise HTTPException(413,"PDF limited to 30 pages")
   content="\\n".join((page.extract_text() or "") for page in reader.pages)
  else:
   from docx import Document
   import io
   doc=Document(io.BytesIO(raw))
   content="\\n".join(p.text for p in doc.paragraphs)
 except HTTPException: raise
 except Exception: raise HTTPException(400,"Could not parse document. Ensure it is valid and text-readable.")
 if not content.strip(): raise HTTPException(400,"Empty document or no extractable text")
 did=db.add_document(uid,name,content[:200000]); return {"id":did,"name":name,"characters":len(content)}
@app.delete("/documents/{did}")
def remove_document(did:int,uid:int=Depends(current_user)):
 if not db.delete_document(uid,did): raise HTTPException(404,"Document not found")
 return {"status":"deleted"}
@app.delete("/conversations/{cid}")
def delete_conversation(cid:int,uid:int=Depends(current_user)):
 if not db.delete_conversation(uid,cid): raise HTTPException(404,"Conversation not found")
 return {"status":"deleted"}
