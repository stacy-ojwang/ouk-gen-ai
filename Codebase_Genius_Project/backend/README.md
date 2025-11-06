# Codebase Genius

An autonomous multi-agent system that generates high-quality Markdown documentation for a public GitHub repository. Optimized for Python/Jac repositories and generalizable to others.

## Features
- Supervisor orchestrating Repo Mapper, Code Analyzer, DocGenie
- Repo Mapper: clone + file tree + README summary
- Code Analyzer: builds a Code Context Graph (CCG) with relationships (calls, imports, classes)
- DocGenie: synthesizes final documentation with diagrams
- HTTP API to submit repository URL and download generated docs

## Repository Structure
```
backend/
  jac/
    agents.jac         # Jac agents (Supervisor, Repo Mapper, Code Analyzer, DocGenie)
    codegen.jac        # Walkers for pipeline execution
  src/
    api.py             # HTTP API server
    repomapper.py      # Clone + tree + readme summary entry points for Jac
    readme_summariser.py
    code_analyzer.py
    ccg.py
    docgenie.py
  requirements.txt
outputs/
```

## Setup

1. Create virtual environment and install dependencies
```
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r backend/requirements.txt
```

2. Run API server
```
python backend/src/api.py
```
The server runs on http://127.0.0.1:8000

## API
- POST /api/generate-docs
  - JSON: { "repo_url": "https://github.com/owner/repo" }
  - Response: { "output_path": "outputs/<repo_name>/docs.md" }

- GET /api/download?repo=<repo_name>
  - Downloads the docs.md file

## Notes
- Uses Git CLI to clone
- Uses tree-sitter-python (optional) and ast fallback for Python
- Generates Mermaid diagrams
