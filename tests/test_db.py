from myai import db
def test_notes_are_user_scoped(tmp_path,monkeypatch):
 monkeypatch.setattr(db,"DB",tmp_path/"test.sqlite"); db.init_db()
 with db.connect() as c:
  c.execute("INSERT INTO users(username,password_hash) VALUES('user1','hash')"); c.execute("INSERT INTO users(username,password_hash) VALUES('user2','hash')")
 nid=db.add_note(1,"Title","secret note")
 assert db.delete_note(2,nid)==0 and len(db.get_notes(1))==1 and len(db.get_notes(2))==0
def test_document_scoping(tmp_path,monkeypatch):
 monkeypatch.setattr(db,"DB",tmp_path/"docs.sqlite"); db.init_db()
 with db.connect() as c: c.execute("INSERT INTO users(username,password_hash) VALUES('owner','hash')")
 did=db.add_document(1,"file.txt","private contents")
 assert len(db.get_documents(1))==1 and db.delete_document(2,did)==0
def test_conversation_delete_is_owner_scoped(tmp_path,monkeypatch):
 monkeypatch.setattr(db,"DB",tmp_path/"chat.sqlite"); db.init_db()
 with db.connect() as c:
  c.execute("INSERT INTO users(username,password_hash) VALUES('a','h')");c.execute("INSERT INTO users(username,password_hash) VALUES('b','h')")
 cid=db.new_conversation(1,"title");db.add_message(cid,"user","hello")
 assert db.delete_conversation(2,cid) is False and db.delete_conversation(1,cid) is True
