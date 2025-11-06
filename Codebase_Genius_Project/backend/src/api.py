from fastapi import FastAPI, HTTPException, Response
from fastapi.responses import FileResponse
from pydantic import BaseModel
import os
import shutil

from .repomapper import clone_repo, build_file_tree, render_file_tree_ascii
from .readme_summariser import summarise_readme
from .code_analyzer import list_python_files, prioritize_files, analyze_python_files
from .docgenie import write_markdown

app = FastAPI(title="Codebase Genius API")

class GenerateRequest(BaseModel):
    repo_url: str


def repo_name_from_url(url: str) -> str:
    name = url.rstrip('/').split('/')[-1]
    if name.endswith('.git'):
        name = name[:-4]
    return name or 'repo'


@app.post("/api/generate-docs")
async def generate_docs(req: GenerateRequest):
    try:
        tmp = clone_repo(req.repo_url)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

    try:
        tree = build_file_tree(tmp)
        ascii_tree = render_file_tree_ascii(tree)
        readme_summary = summarise_readme(tmp)
        py_files = list_python_files(tmp)
        prioritized = prioritize_files(py_files)
        g = analyze_python_files(prioritized[:200])  # cap for performance

        project = repo_name_from_url(req.repo_url)
        out_dir = os.path.join(os.getcwd(), 'outputs', project)
        context = {
            'project_name': project,
            'readme_summary': readme_summary,
            'file_tree_ascii': ascii_tree,
            'prioritized_entrypoints': [os.path.basename(p) for p in prioritized if os.path.basename(p) in {"main.py", "app.py", "run.py"}],
            'symbol_count': g.g.number_of_nodes(),
            'mermaid_diagram': g.to_mermaid(),
        }
        md_path = write_markdown(out_dir, context)
        return {"output_path": md_path}
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


@app.get("/api/download")
async def download(repo: str):
    path = os.path.join(os.getcwd(), 'outputs', repo, 'docs.md')
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail="Report not found")
    return FileResponse(path, media_type='text/markdown', filename='docs.md')


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
