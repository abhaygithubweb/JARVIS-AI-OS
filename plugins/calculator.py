"""
JARVIS v10 - Safe Math Calculator Plugin
"""
import ast
import math
import operator as op

OPERATORS = {
    ast.Add: op.add,
    ast.Sub: op.sub,
    ast.Mult: op.mul,
    ast.Div: op.truediv,
    ast.FloorDiv: op.floordiv,
    ast.Mod: op.mod,
    ast.Pow: op.pow,
    ast.USub: op.neg,
    ast.UAdd: op.pos,
}


def _eval_node(node):
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in OPERATORS:
        return OPERATORS[type(node.op)](_eval_node(node.left), _eval_node(node.right))
    if isinstance(node, ast.UnaryOp) and type(node.op) in OPERATORS:
        return OPERATORS[type(node.op)](_eval_node(node.operand))
    raise ValueError("Unsupported expression")


def calculate(expr: str = ""):
    expr = expr.strip()
    if not expr:
        return "Please provide a math expression to calculate."

    # Normalize spoken math words
    cleaned = (
        expr.lower()
        .replace("x", "*")
        .replace("into", "*")
        .replace("multiplied by", "*")
        .replace("divided by", "/")
        .replace("plus", "+")
        .replace("minus", "-")
        .replace("power", "**")
        .replace("^", "**")
    )

    try:
        if cleaned.startswith("sqrt "):
            val = float(cleaned.replace("sqrt ", "").strip())
            res = math.sqrt(val)
        else:
            tree = ast.parse(cleaned, mode="eval")
            res = _eval_node(tree.body)

        if isinstance(res, float) and res.is_integer():
            res = int(res)
        else:
            res = round(res, 4)

        return f"The result is {res}."
    except Exception:
        return f"Sorry sir, I could not calculate '{expr}'."


def register(router):
    router.register("calculate", calculate, prefix=True)
    router.register("calc", calculate, prefix=True)
    router.register("math", calculate, prefix=True)
    router.register("solve", calculate, prefix=True)
