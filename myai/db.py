"""SQLite persistence for accounts, conversations, messages, notes and feedback."""
import sqlite3, os
from pathlib import Path
DB=Path(os.getenv("MYAI_DB_PATH",str(Path(__file__).resolve().parents[1]/"data"/"myai.sqlite3")))
def connect():
 DB.parent.mkdir(parents=True,exist_ok=True); c=sqlite3.connect(DB); c.row_factory=sqlite3.Row; c.execute("PRAGMA foreign_keys=ON"); return c
def init_db():
 with connect() as c:
  c.executescript("""
  CREATE TABLE IF NOT EXISTS revoked_tokens(jti TEXT PRIMARY KEY,expires_at INTEGER NOT NULL);\n  CREATE TABLE IF NOT EXISTS knowledge_chunks(id INTEGER PRIMARY KEY,user_id INTEGER NOT NULL,source_type TEXT NOT NULL,source_id INTEGER NOT NULL,source_name TEXT NOT NULL,chunk_index INTEGER NOT NULL,text TEXT NOT NULL,created_at TEXT DEFAULT CURRENT_TIMESTAMP,UNIQUE(user_id,source_type,source_id,chunk_index),FOREIGN KEY(user_id) REFERENCES users(id));
  CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, username TEXT UNIQUE, password_hash TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP);
  CREATE TABLE IF NOT EXISTS conversations(id INTEGER PRIMARY KEY, user_id INTEGER, title TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP, FOREIGN KEY(user_id) REFERENCES users(id));
  CREATE TABLE IF NOT EXISTS messages(id INTEGER PRIMARY KEY, conversation_id INTEGER, role TEXT, content TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP, FOREIGN KEY(conversation_id) REFERENCES conversations(id));
  CREATE TABLE IF NOT EXISTS feedback(id INTEGER PRIMARY KEY, message_id INTEGER, rating INTEGER, note TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP);
  CREATE TABLE IF NOT EXISTS notes(id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL, title TEXT NOT NULL, content TEXT NOT NULL, created_at TEXT DEFAULT CURRENT_TIMESTAMP, FOREIGN KEY(user_id) REFERENCES users(id));\n  CREATE TABLE IF NOT EXISTS documents(id INTEGER PRIMARY KEY,user_id INTEGER NOT NULL,name TEXT NOT NULL,content TEXT NOT NULL,created_at TEXT DEFAULT CURRENT_TIMESTAMP,FOREIGN KEY(user_id) REFERENCES users(id));
  """)
def new_conversation(user_id,title):
 with connect() as c: cur=c.execute("INSERT INTO conversations(user_id,title) VALUES(?,?)",(user_id,title[:120])); return cur.lastrowid
def add_message(cid,role,content):
 with connect() as c: cur=c.execute("INSERT INTO messages(conversation_id,role,content) VALUES(?,?,?)",(cid,role,content)); return cur.lastrowid
def get_conversations(uid):
 with connect() as c: return [dict(r) for r in c.execute("SELECT id,title,created_at FROM conversations WHERE user_id=? ORDER BY id DESC LIMIT 100",(uid,))]
def get_messages(cid):
 with connect() as c: return [dict(r) for r in c.execute("SELECT role,content,created_at FROM messages WHERE conversation_id=? ORDER BY id",(cid,))]
def owned(cid,uid):
 with connect() as c: return c.execute("SELECT 1 FROM conversations WHERE id=? AND user_id=?",(cid,uid)).fetchone() is not None
def list_notes(uid):
 with connect() as c: return [dict(r) for r in c.execute("SELECT id,title,created_at FROM notes WHERE user_id=? ORDER BY id DESC",(uid,))]
def add_note(uid,title,content):
 with connect() as c: cur=c.execute("INSERT INTO notes(user_id,title,content) VALUES(?,?,?)",(uid,title[:160],content)); return cur.lastrowid
def get_notes(uid):
 with connect() as c: return [dict(r) for r in c.execute("SELECT id,title,content FROM notes WHERE user_id=?",(uid,))]
def delete_note(uid,nid):
 with connect() as c: return c.execute("DELETE FROM notes WHERE id=? AND user_id=?",(nid,uid)).rowcount

def delete_conversation(uid,cid):
 with connect() as c:
  row=c.execute("SELECT id FROM conversations WHERE id=? AND user_id=?",(cid,uid)).fetchone()
  if not row: return False
  c.execute("DELETE FROM feedback WHERE message_id IN (SELECT id FROM messages WHERE conversation_id=?)",(cid,)); c.execute("DELETE FROM messages WHERE conversation_id=?",(cid,)); c.execute("DELETE FROM conversations WHERE id=? AND user_id=?",(cid,uid)); return True
def add_document(uid,name,content):
 with connect() as c: cur=c.execute("INSERT INTO documents(user_id,name,content) VALUES(?,?,?)",(uid,name,content)); return cur.lastrowid
def list_documents(uid):
 with connect() as c: return [dict(r) for r in c.execute("SELECT id,name,created_at FROM documents WHERE user_id=? ORDER BY id DESC",(uid,))]
def get_documents(uid):
 with connect() as c: return [dict(r) for r in c.execute("SELECT id,name,content FROM documents WHERE user_id=?",(uid,))]
def delete_document(uid,did):
 with connect() as c: return c.execute("DELETE FROM documents WHERE id=? AND user_id=?",(did,uid)).rowcount

def revoke_token(jti,expires_at):
 if not jti:return
 with connect() as c: c.execute("INSERT OR REPLACE INTO revoked_tokens(jti,expires_at) VALUES(?,?)",(jti,int(expires_at)))
def token_revoked(jti):
 if not jti:return False
 with connect() as c: return c.execute("SELECT 1 FROM revoked_tokens WHERE jti=? AND expires_at>strftime('%s','now')",(jti,)).fetchone() is not None
def prune_revoked_tokens():
 with connect() as c: c.execute("DELETE FROM revoked_tokens WHERE expires_at<=strftime('%s','now')")


def replace_knowledge_chunks(uid,source_type,source_id,source_name,chunks):
 with connect() as c:
  c.execute("DELETE FROM knowledge_chunks WHERE user_id=? AND source_type=? AND source_id=?",(uid,source_type,source_id))
  c.executemany("INSERT INTO knowledge_chunks(user_id,source_type,source_id,source_name,chunk_index,text) VALUES(?,?,?,?,?,?)",[(uid,source_type,source_id,source_name,i,t) for i,t in enumerate(chunks)])

def get_knowledge_chunks(uid):
 with connect() as c:return [dict(r) for r in c.execute("SELECT source_type,source_id,source_name,chunk_index,text FROM knowledge_chunks WHERE user_id=? ORDER BY id",(uid,))]

def clear_knowledge_index(uid):
 with connect() as c:c.execute("DELETE FROM knowledge_chunks WHERE user_id=?",(uid,))
