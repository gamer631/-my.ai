from myai.auth import hash_password,verify_password,token,read_token
def test_password_hash_roundtrip():
 h=hash_password("correct-long-password"); assert verify_password("correct-long-password",h); assert not verify_password("wrong-password",h)
def test_token_roundtrip():
 t=token(7); assert read_token(t)==7; assert read_token(t+"bad") is None
