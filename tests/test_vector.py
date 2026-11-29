from myai.vector import vectorize,cosine,rank
def test_vector_normalized():
 v=vectorize("python code python")
 assert abs(cosine(v,v)-1)<1e-6
def test_empty():
 assert vectorize("")=={} and rank("!!!",[{"text":"python"}])==[]
def test_phrase_relevance():
 items=[{"source":"a","text":"weather clouds rainfall"},{"source":"b","text":"python programming loops"}]
 assert rank("python programming",items)[0]["source"]=="b"
def test_cosine_orthogonal():
 assert cosine(vectorize("apple fruit"),vectorize("python code"))==0
