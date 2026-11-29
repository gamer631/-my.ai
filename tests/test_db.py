from myai import db
def test_notes_are_user_scoped(tmp_path,monkeypatch):
 monkeypatch.setattr(db,"DB",tmp_path/"test.sqlite")
 db.init_db()
 with db.connect() as c:
  c.execute("INSERT INTO users(username,password_hash) VALUES('user1','hash')")
  c.execute("INSERT INTO users(username,password_hash) VALUES('user2','hash')")
 nid=db.add_note(1,"Title","secret note")
 assert db.delete_note(2,nid)==0
 assert len(db.get_notes(1))==1 and len(db.get_notes(2))==0
