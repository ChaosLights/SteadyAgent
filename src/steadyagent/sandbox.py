"""Static validation + restricted execution of compiled check code.

Compiled checks are small pure functions ``def check(args, data, ctx) -> bool``.
Before a check is accepted we parse it and reject anything outside a whitelist
(no imports, no I/O, no dunder access, no while-loops, only safe builtins and a
few read-only methods). Execution uses a builtins dict that only contains the
whitelisted functions.
"""

from __future__ import annotations

import ast
from typing import Any, Callable

SAFE_BUILTINS: dict[str, Any] = {
    "len": len, "any": any, "all": all, "sum": sum, "min": min, "max": max,
    "abs": abs, "round": round, "str": str, "int": int, "float": float,
    "bool": bool, "set": set, "list": list, "dict": dict, "tuple": tuple,
    "sorted": sorted, "range": range, "enumerate": enumerate, "zip": zip,
    "isinstance": isinstance, "None": None, "True": True, "False": False,
}

SAFE_METHODS = {
    # dict / list / str read-only helpers
    "get", "keys", "values", "items", "count", "index",
    "lower", "upper", "strip", "lstrip", "rstrip", "startswith", "endswith",
    "split", "replace", "join", "isdigit",
    # ctx API (see runtime/context.py)
    "confirmation_mentions", "user_mentioned", "times_executed",
}
SAFE_ATTRS = SAFE_METHODS | {"verified_user_id", "user_confirmed", "executed_tools"}

FORBIDDEN_NODES = (
    ast.Import, ast.ImportFrom, ast.While, ast.With, ast.AsyncWith, ast.Try,
    ast.Raise, ast.Global, ast.Nonlocal, ast.ClassDef, ast.AsyncFunctionDef,
    ast.Await, ast.Yield, ast.YieldFrom, ast.Delete, ast.Lambda,
)

PARAMS = ("args", "data", "ctx")


class UnsafeCode(ValueError):
    pass


def validate_check_source(src: str) -> str:
    """Return the function name if ``src`` is one safe ``def f(args, data, ctx)``."""
    try:
        tree = ast.parse(src)
    except SyntaxError as e:
        raise UnsafeCode(f"syntax error: {e}") from e
    funcs = [n for n in tree.body if isinstance(n, ast.FunctionDef)]
    if len(tree.body) != 1 or len(funcs) != 1:
        raise UnsafeCode("code must contain exactly one top-level function")
    fn = funcs[0]
    if tuple(a.arg for a in fn.args.args) != PARAMS:
        raise UnsafeCode(f"signature must be ({', '.join(PARAMS)})")
    if fn.decorator_list:
        raise UnsafeCode("decorators are not allowed")
    _check_nodes(fn, allow_nested_def=False)
    return fn.name


def validate_expression(expr: str) -> None:
    """Validate a single expression (used for fetch arguments)."""
    try:
        tree = ast.parse(expr, mode="eval")
    except SyntaxError as e:
        raise UnsafeCode(f"syntax error: {e}") from e
    _check_nodes(tree, allow_nested_def=False)


def _check_nodes(root: ast.AST, allow_nested_def: bool) -> None:
    for node in ast.walk(root):
        if isinstance(node, FORBIDDEN_NODES):
            raise UnsafeCode(f"forbidden syntax: {type(node).__name__}")
        if isinstance(node, ast.FunctionDef) and node is not root and not allow_nested_def:
            raise UnsafeCode("nested functions are not allowed")
        if isinstance(node, ast.Attribute):
            if node.attr.startswith("_") or node.attr not in SAFE_ATTRS:
                raise UnsafeCode(f"attribute not allowed: .{node.attr}")
        if isinstance(node, ast.Name):
            if node.id.startswith("__"):
                raise UnsafeCode(f"name not allowed: {node.id}")
        if isinstance(node, ast.Call):
            f = node.func
            if isinstance(f, ast.Name):
                if f.id not in SAFE_BUILTINS:
                    raise UnsafeCode(f"call not allowed: {f.id}()")
            elif isinstance(f, ast.Attribute):
                if f.attr not in SAFE_METHODS:
                    raise UnsafeCode(f"method not allowed: .{f.attr}()")
            else:
                raise UnsafeCode("only direct calls are allowed")


def compile_check(src: str) -> Callable[[dict, dict, Any], bool]:
    name = validate_check_source(src)
    env: dict[str, Any] = {"__builtins__": dict(SAFE_BUILTINS)}
    exec(compile(src, f"<check:{name}>", "exec"), env)  # noqa: S102 - validated above
    return env[name]


def eval_expression(expr: str, scope: dict[str, Any]) -> Any:
    validate_expression(expr)
    env = {"__builtins__": dict(SAFE_BUILTINS)}
    return eval(compile(expr, "<expr>", "eval"), env, dict(scope))  # noqa: S307


class StrictDict(dict):
    """dict whose missing-key access raises a KeyError naming the path.

    Used during validation to detect checks that reference fields that do not
    exist in real records ("field-existence check").
    """

    def __init__(self, data: dict, path: str = "data"):
        super().__init__()
        self._path = path
        for k, v in data.items():
            super().__setitem__(k, strictify(v, f"{path}.{k}"))

    def __getitem__(self, key):
        if not super().__contains__(key):
            raise KeyError(f"missing field {self._path}.{key}")
        return super().__getitem__(key)


def strictify(v: Any, path: str = "data") -> Any:
    if isinstance(v, StrictDict):
        return v
    if isinstance(v, dict):
        return StrictDict(v, path)
    if isinstance(v, list):
        return [strictify(x, f"{path}[]") for x in v]
    return v
