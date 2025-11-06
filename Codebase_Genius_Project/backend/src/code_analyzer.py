import ast
import os
from typing import Dict, Any, List, Tuple
from .ccg import CodeContextGraph, Symbol

ENTRY_FILES = {"main.py", "app.py", "run.py"}


def list_python_files(repo_root: str) -> List[str]:
    files = []
    for root, dirs, filenames in os.walk(repo_root):
        dirs[:] = [d for d in dirs if d not in {'.git', 'node_modules', '__pycache__', 'venv', '.venv'}]
        for fname in filenames:
            if fname.endswith('.py'):
                files.append(os.path.join(root, fname))
    return files


def prioritize_files(files: List[str]) -> List[str]:
    # entry points first
    scored = []
    for f in files:
        name = os.path.basename(f)
        score = 100 if name in ENTRY_FILES else 10
        package_init = 50 if name == "__init__.py" else 0
        scored.append((score + package_init, f))
    scored.sort(reverse=True)
    return [f for _, f in scored]


def analyze_python_files(files: List[str]) -> CodeContextGraph:
    g = CodeContextGraph()
    functions_by_name: Dict[str, Symbol] = {}

    for path in files:
        try:
            with open(path, 'r', encoding='utf-8', errors='ignore') as f:
                src = f.read()
        except Exception:
            continue
        try:
            tree = ast.parse(src)
        except SyntaxError:
            continue

        module_sym = Symbol(kind='module', name=os.path.basename(path), file=path, line=0)
        g.add_symbol(module_sym)

        class FuncVisitor(ast.NodeVisitor):
            def __init__(self, file_path: str):
                self.file_path = file_path
                self.current_class: List[str] = []
                self.current_func: List[Tuple[str, int]] = []

            def visit_ClassDef(self, node: ast.ClassDef):
                sym = Symbol(kind='class', name=node.name, file=self.file_path, line=node.lineno)
                g.add_symbol(sym)
                self.current_class.append(node.name)
                self.generic_visit(node)
                self.current_class.pop()

            def visit_FunctionDef(self, node: ast.FunctionDef):
                qualified = node.name if not self.current_class else f"{self.current_class[-1]}.{node.name}"
                sym = Symbol(kind='function', name=qualified, file=self.file_path, line=node.lineno)
                g.add_symbol(sym)
                functions_by_name.setdefault(sym.name, sym)
                self.current_func.append((sym.name, node.lineno))
                self.generic_visit(node)
                self.current_func.pop()

            def visit_Call(self, node: ast.Call):
                # best-effort: capture direct Name and Attribute forms
                if self.current_func:
                    caller_name, _ = self.current_func[-1]
                    callee = None
                    if isinstance(node.func, ast.Name):
                        callee = node.func.id
                    elif isinstance(node.func, ast.Attribute):
                        # e.g., obj.method -> method
                        callee = node.func.attr
                    if callee and caller_name in functions_by_name:
                        # map to any function/class method with this short name if exists
                        target_sym = None
                        if callee in functions_by_name:
                            target_sym = functions_by_name[callee]
                        else:
                            # try matching .method forms
                            for k, v in functions_by_name.items():
                                if k.endswith(f".{callee}"):
                                    target_sym = v
                                    break
                        if target_sym:
                            g.relate(functions_by_name[caller_name], target_sym, 'calls')
                self.generic_visit(node)

        FuncVisitor(path).visit(tree)

    return g
