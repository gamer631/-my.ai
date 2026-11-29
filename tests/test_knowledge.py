from myai.knowledge import tokenize,search_notes,search_documents
def test_tokenizer(): assert "python" in tokenize("Python testing 123")
def test_private_note_search():
 docs=search_notes("python", [{"id":2,"title":"python guide","content":"python loops and functions"}])
 assert docs and "Private note" in docs[0]["source"]
def test_document_retrieval():
 docs=search_documents("python", [{"id":1,"name":"lesson.txt","content":"python functions and classes"}])
 assert docs and "Document: lesson.txt" in docs[0]["source"]
def test_chunk_labels():
 docs=search_documents("python", [{"id":1,"name":"lesson.txt","content":"python "+("x " * 2200)}])
 assert "chunk" in docs[0]["source"]
def test_ranking_prefers_relevant_text():
 docs=search_notes("python loops", [
 {"id":1,"title":"weather","content":"clouds and rain"},
 {"id":2,"title":"python","content":"python loops iteration"}
 ])
 assert docs[0]["source"].endswith("python")
def test_empty_query():
 assert search_notes("!!!", [{"id":1,"title":"python","content":"python"}])==[]
