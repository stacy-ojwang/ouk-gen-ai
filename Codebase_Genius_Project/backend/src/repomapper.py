import os
import shutil
import tempfile
import subprocess
from typing import Dict, Any, List
from anytree import Node, RenderTree

IGNORE_DIRS = {'.git', 'node_modules', '__pycache__', '.venv', 'venv', '.mypy_cache', '.pytest_cache'}


def clone_repo(repo_url: str) -> str:
    if not repo_url.startswith("http") and not repo_url.startswith("git@"):  # rudimentary validation
        raise ValueError("Invalid repository URL")
    tmp_dir = tempfile.mkdtemp(prefix="cbg_")
    try:
        subprocess.check_call(["git", "clone", "--depth", "1", repo_url, tmp_dir])
    except subprocess.CalledProcessError as e:
        shutil.rmtree(tmp_dir, ignore_errors=True)
        raise RuntimeError(f"Failed to clone repository: {e}")
    return tmp_dir


def build_file_tree(root: str) -> Dict[str, Any]:
    def walk(path: str) -> Dict[str, Any]:
        items = []
        try:
            for name in sorted(os.listdir(path)):
                if name in IGNORE_DIRS:
                    continue
                full = os.path.join(path, name)
                if os.path.isdir(full):
                    items.append({"type": "dir", "name": name, "children": walk(full)})
                else:
                    items.append({"type": "file", "name": name})
        except PermissionError:
            pass
        return items

    return {"type": "dir", "name": os.path.basename(root.rstrip(os.sep)), "children": walk(root)}


def render_file_tree_ascii(tree: Dict[str, Any]) -> str:
    # Simple ASCII rendering using anytree-like approach
    def add_nodes(parent_node: Node, children: List[Dict[str, Any]]):
        for c in children:
            label = f"{c['name']}/" if c["type"] == "dir" else c['name']
            n = Node(label, parent=parent_node)
            if c["type"] == "dir":
                add_nodes(n, c.get("children", []))

    root_label = tree['name'] + '/'
    root = Node(root_label)
    add_nodes(root, tree.get('children', []))

    lines = []
    for pre, fill, node in RenderTree(root):
        lines.append(f"{pre}{node.name}")
    return "\n".join(lines)
