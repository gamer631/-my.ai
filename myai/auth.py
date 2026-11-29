"""Minimal password/token auth. Configure MYAI_SECRET before network deployment."""
import os,hashlib,hmac,base64,json,time,secrets
SECRET=os.getenv("MYAI_SECRET","development-only-change-this-secret")
def hash_password(password,salt=None):
 salt=salt or secrets.token_hex(16); digest=hashlib.pbkdf2_hmac("sha256",password.encode(),salt.encode(),240000).hex(); return salt+"$"+digest
def verify_password(password,stored):
 try: salt,digest=stored.split("$"); return hmac.compare_digest(hash_password(password,salt).split("$")[1],digest)
 except ValueError: return False
def token(uid):
 payload={"uid":uid,"exp":int(time.time())+86400,"jti":secrets.token_hex(16)}; raw=json.dumps(payload,separators=(",",":" )).encode(); b=base64.urlsafe_b64encode(raw).decode().rstrip("="); sig=hmac.new(SECRET.encode(),b.encode(),hashlib.sha256).hexdigest(); return b+"."+sig
def read_token_payload(tok):
 try:
  b,sig=tok.split("."); expected=hmac.new(SECRET.encode(),b.encode(),hashlib.sha256).hexdigest()
  if not hmac.compare_digest(sig,expected): return None
  payload=json.loads(base64.urlsafe_b64decode(b+"="*(-len(b)%4)))
  return payload if payload.get("exp",0)>time.time() and payload.get("uid") else None
 except Exception: return None
\ndef read_token(tok):\n payload=read_token_payload(tok)\n return payload.get("uid") if payload else None\n