from dataclasses import dataclass, field
from typing import Dict, List, Set, Tuple
import networkx as nx

@dataclass
class Symbol:
    kind: str  # 'function'|'class'|'module'
    name: str
    file: str
    line: int = 0
    meta: dict = field(default_factory=dict)

class CodeContextGraph:
    def __init__(self):
        self.g = nx.DiGraph()

    def add_symbol(self, sym: Symbol):
        node_id = self._node_id(sym)
        self.g.add_node(node_id, **sym.__dict__)

    def _node_id(self, sym: Symbol) -> str:
        return f"{sym.kind}:{sym.file}:{sym.name}:{sym.line}"

    def relate(self, src: Symbol, dst: Symbol, rel: str):
        self.g.add_edge(self._node_id(src), self._node_id(dst), type=rel)

    def calls_into(self, target_name: str) -> List[Tuple[str, str]]:
        results = []
        for u, v, data in self.g.edges(data=True):
            if data.get('type') == 'calls':
                tgt = self.g.nodes[v]
                if tgt.get('name') == target_name and self.g.nodes[u].get('kind') == 'function':
                    results.append((self.g.nodes[u]['name'], tgt['name']))
        return results

    def functions_calling(self, name: str) -> List[str]:
        return [caller for caller, callee in self.calls_into(name)]

    def to_mermaid(self) -> str:
        # Simple call graph diagram
        lines = ["graph TD"]
        for u, v, data in self.g.edges(data=True):
            if data.get('type') == 'calls':
                u_name = self.g.nodes[u]['name']
                v_name = self.g.nodes[v]['name']
                lines.append(f"    {u_name} --> {v_name}")
        return "\n".join(lines)
