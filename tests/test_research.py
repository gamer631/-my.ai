from myai.research import search
import pytest
def test_disabled(monkeypatch):
 monkeypatch.delenv("BRAVE_SEARCH_API_KEY",raising=False)
 with pytest.raises(RuntimeError): search("test")
def test_query_validation(monkeypatch):
 monkeypatch.setenv("BRAVE_SEARCH_API_KEY","fake")
 with pytest.raises(ValueError): search(" ")
 with pytest.raises(ValueError): search("x"*501)
