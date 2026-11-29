from myai.knowledge import tokenize,search_notes,search_documents
def test_tokenizer(): assert "python" in tokenize("Python testing 123")
def test_private_note_search():
 docs=search_notes("python", [{"id":2,"title":"python guide","content":"python loops and functions"}])
 assert docs and "Private note" in docs[0]["source"]
def test_document_retrieval():
 docs=search_documents("python", [{"id":1,"name":"lesson.txt","content":"python functions and classes"}])
 assert docs and "Document: lesson.txt" in docs[0]["source"]
