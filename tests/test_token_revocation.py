from myai import db,auth
def test_revoked_token(tmp_path,monkeypatch):
 monkeypatch.setattr(db,"DB",tmp_path/"rev.sqlite");db.init_db()
 token=auth.token(5); payload=auth.read_token_payload(token)
 assert payload["uid"]==5 and payload.get("jti")
 db.revoke_token(payload["jti"],payload["exp"])
 assert db.token_revoked(payload["jti"])
def test_expired_revocation_is_ignored(tmp_path,monkeypatch):
 monkeypatch.setattr(db,"DB",tmp_path/"rev2.sqlite");db.init_db()
 db.revoke_token("expired",1)
 assert not db.token_revoked("expired")
