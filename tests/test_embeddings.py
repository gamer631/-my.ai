from myai.embeddings import embed
import pytest
def test_bounds():
 with pytest.raises(ValueError): embed([])
 with pytest.raises(ValueError): embed(["x"*4001])
 with pytest.raises(ValueError): embed(["x"]*33)
