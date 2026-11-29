import pytest
from myai.tools import arithmetic
def test_arithmetic_safe(): assert arithmetic("(2+3)*4")==20
def test_arithmetic_blocks_code(): 
 with pytest.raises(ValueError): arithmetic("__import__('os').system('echo unsafe')")
