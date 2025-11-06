import os
from typing import Dict, Any
from jinja2 import Template

DOC_TEMPLATE = Template(
    """
# {{ project_name }} — Codebase Genius Report

## Overview
{{ readme_summary }}

## File Tree
```
{{ file_tree_ascii }}
```

## Analysis Strategy
- Entry points prioritized: {{ prioritized_entrypoints|join(', ') if prioritized_entrypoints else 'None detected' }}
- Iterative coverage of modules based on impact and relationships

## API Reference (Extracted)
- Functions/Classes identified: {{ symbol_count }}

### Call Graph (Mermaid)
```mermaid
{{ mermaid_diagram }}
```

## How to Use
1. Install dependencies per README or setup.py if provided
2. Review entry points and run the application with the appropriate command

## Notes
- Diagram is approximated from static AST analysis
- For dynamic dispatch and advanced patterns, additional runtime tracing can improve fidelity
"""
)


def write_markdown(output_dir: str, context: Dict[str, Any]) -> str:
    os.makedirs(output_dir, exist_ok=True)
    md = DOC_TEMPLATE.render(**context)
    path = os.path.join(output_dir, 'docs.md')
    with open(path, 'w', encoding='utf-8') as f:
        f.write(md)
    return path
