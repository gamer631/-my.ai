"""Safe, bounded helper tools for arithmetic and text."""
import ast,operator
OPS={ast.Add:operator.add,ast.Sub:operator.sub,ast.Mult:operator.mul,ast.Div:operator.truediv,ast.Pow:operator.pow}
def arithmetic(expression):
 if len(expression)>200: raise ValueError("Expression too long")
 def run(n):
  if isinstance(n,ast.Expression): return run(n.body)
  if isinstance(n,ast.Constant) and isinstance(n.value,(int,float)): return n.value
  if isinstance(n,ast.BinOp) and type(n.op) in OPS:
   if isinstance(n.op,ast.Pow) and abs(n.right.value)>8: raise ValueError("Exponent bound exceeded")
   return OPS[type(n.op)](run(n.left),run(n.right))
  if isinstance(n,ast.UnaryOp) and isinstance(n.op,(ast.UAdd,ast.USub)): return run(n.operand)*(1 if isinstance(n.op,ast.UAdd) else -1)
  raise ValueError("Unsupported expression")
 return run(ast.parse(expression,mode="eval"))
