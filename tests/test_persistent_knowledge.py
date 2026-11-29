from myai import db
from myai.knowledge import persistent_search

def test_persistent_index_is_user_scoped(tmp_path,monkeypatch):
 monkeypatch.setattr(db,"DB",tmp_path/"index.sqlite");db.init_db()
 with db.connect() as c:
  c.execute("INSERT INTO users(username,password_hash) VALUES('a','h')")
  c.execute("INSERT INTO users(username,password_hash) VALUES('b','h')")
 db.replace_knowledge_chunks(1,"note",1,"python",["python function loops"])
 assert persistent_search("python loops",1)
 assert persistent_search("python loops",2)==[]

def test_index_replacement_and_clear(tmp_path,monkeypatch):
 monkeypatch.setattr(db,"DB",tmp_path/"index.sqlite");db.init_db()
 with db.connect() as c:c.execute("INSERT INTO users(username,password_hash) VALUES('a','h')")
 db.replace_knowledge_chunks(1,"document",2,"file",["first","second"])
 db.replace_knowledge_chunks(1,"document",2,"file",["updated"])
 assert len(db.get_knowledge_chunks(1))==1 and db.get_knowledge_chunks(1)[0]["text"]=="updated"
 db.clear_knowledge_index(1);assert db.get_knowledge_chunks(1)==[]
