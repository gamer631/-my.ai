import pytest
from myai.tools import arithmetic
def test_arithmetic_safe(): assert arithmetic("(2+3)*4")==20
def test_arithmetic_blocks_code():
 with pytest.raises(ValueError): arithmetic("__import__('os').system('echo unsafe')")
def test_pow_attribute_bypass_prevented():
 with pytest.raises(ValueError): arithmetic("2 ** (3+2)")
def test_pow_exponent_bound():
 with pytest.raises(ValueError): arithmetic("2 ** 99")
def test_division_zero():
 with pytest.raises(ValueError): arithmetic("4/0")
def test_expression_length():
 with pytest.raises(ValueError): arithmetic("1"*201)
def test_nested_expression_bound():
 with pytest.raises(ValueError): arithmetic("("*25+"1"+")"*25)
