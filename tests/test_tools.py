import pytest
from myai.tools import arithmetic
def test_arithmetic_safe(): assert arithmetic("(2+3)*4")==20
def test_arithmetic_blocks_code():
 with pytest.raises(ValueError): arithmetic("__import__('os').system('echo unsafe')")
def test_exponent_limit():
 with pytest.raises(ValueError): arithmetic("2 ** 9")
def test_division_zero():
 with pytest.raises(ValueError): arithmetic("4/0")
def test_expression_length():
 with pytest.raises(ValueError): arithmetic("1"*201)
def test_nested_expression_bound():
 with pytest.raises(ValueError): arithmetic("-"*25+"1")
def test_computed_exponent_is_safe(): assert arithmetic("2 ** (3+2)")==32
