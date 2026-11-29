from myai.knowledge import tokenize,search_notes
def test_tokenizer():
 assert "python" in tokenize("Python testing 123")
def test_private_note_search():
 docs=search_notes("python", [{"id":2,"title":"python guide","content":"python loops and functions"}])
 assert docs and "Private note" in docs[0]["source"]
