"""Safe bounded arithmetic parser: never evaluates arbitrary Python."""
import ast, operator, math
OPS={ast.Add:operator.add,ast.Sub:operator.sub,ast.Mult:operator.mul,ast.Div:operator.truediv,ast.Pow:operator.pow}
MAX_EXPR=200; MAX_DEPTH=20; MAX_ABS=10**100

def arithmetic(expression):
 if not isinstance(expression,str) or not expression.strip() or len(expression)>MAX_EXPR: raise ValueError("Expression must be a non-empty string of at most 200 characters")
 try: tree=ast.parse(expression,mode="eval")
 except (SyntaxError,ValueError): raise ValueError("Invalid arithmetic expression")
 def run(n,depth=0):
  if depth>MAX_DEPTH: raise ValueError("Expression too deeply nested")
  if isinstance(n,ast.Expression): return run(n.body,depth+1)
  if isinstance(n,ast.Constant) and type(n.value) in (int,float):
   if not math.isfinite(n.value) or abs(n.value)>MAX_ABS: raise ValueError("Number out of bounds")
   return n.value
  if isinstance(n,ast.BinOp) and type(n.op) in OPS:
   left=run(n.left,depth+1); right=run(n.right,depth+1)
   if isinstance(n.op,ast.Pow):
    if not isinstance(right,(int,float)) or abs(right)>8 or abs(left)>10**6: raise ValueError("Exponent bound exceeded")
   if isinstance(n.op,ast.Mult) and abs(left)>MAX_ABS/max(abs(right),1): raise ValueError("Result bound exceeded")
   try: result=OPS[type(n.op)](left,right)
   except (ArithmeticError,OverflowError): raise ValueError("Arithmetic operation failed")
   if isinstance(result,float) and not math.isfinite(result) or abs(result)>MAX_ABS: raise ValueError("Result out of bounds")
   return result
  if isinstance(n,ast.UnaryOp) and isinstance(n.op,(ast.UAdd,ast.USub)): return run(n.operand,depth+1)*(1 if isinstance(n.op,ast.UAdd) else -1)
  raise ValueError("Unsupported expression")
 return run(tree)
