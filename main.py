"""
main.py
-------
Unified CLI entry point for the Rooman Project AI Agent Suite.
Supports 12 specialized agents across 3 categories.
"""

import argparse
import sys
import os
import warnings
import logging
from pathlib import Path

# Suppress Hugging Face warning noise before any model imports.
os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")
os.environ.setdefault("HF_HUB_DISABLE_IMPLICIT_TOKEN", "1")
os.environ.setdefault("HF_HUB_DISABLE_TELEMETRY", "1")
os.environ.setdefault("HF_HUB_DISABLE_UPDATE_CHECK", "1")
os.environ.setdefault("HF_HUB_DISABLE_PROGRESS_BARS", "1")
os.environ.setdefault("TQDM_DISABLE", "1")
os.environ.setdefault("HF_HUB_VERBOSITY", "error")
os.environ.setdefault("TRANSFORMERS_VERBOSITY", "error")
os.environ.setdefault("TRANSFORMERS_NO_ADVISORY_WARNINGS", "1")

warnings.filterwarnings("ignore", category=UserWarning)
warnings.filterwarnings("ignore", message=r".*unauthenticated requests.*", category=UserWarning)
warnings.filterwarnings("ignore", message=r".*HF Hub.*", category=UserWarning)

logging.getLogger("transformers").setLevel(logging.ERROR)
logging.getLogger("transformers.utils").setLevel(logging.ERROR)
logging.getLogger("huggingface_hub").setLevel(logging.ERROR)
logging.getLogger("sentence_transformers").setLevel(logging.ERROR)
logging.getLogger("datasets").setLevel(logging.ERROR)

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich import box

# Category 1: People & HR
from src.ops.knowledge_base import KnowledgeBaseAgent
from src.core.database import init_db

console = Console()

def run_resume_screening(args):
    if args.retrain:
        console.print("[bold cyan]Retraining ranking model…[/bold cyan]")
        train_model(save=True)
        if not args.jd: return

    if not args.jd or not args.resumes:
        console.print("[bold red]Error:[/bold red] --jd and --resumes required for screening.")
        return

    agent = ResumeScreeningAgent(jd_path=args.jd, resume_dir=args.resumes, alpha=args.alpha)
    ranked = agent.screen(top_n=args.top)
    
    table = Table(title="📋 Resume Screening Results", box=box.ROUNDED)
    table.add_column("Rank", justify="center", style="bold yellow")
    table.add_column("Candidate", style="bold white")
    table.add_column("Score", justify="center", style="bold green")
    table.add_column("Fit Summary", width=40)

    for c in ranked:
        table.add_row(f"#{c['rank']}", c["name"], f"{c['score_pct']}%", c["explanation"])
    
    console.print(table)

def main():
    init_db()
    parser = argparse.ArgumentParser(description="Rooman Project AI Agent Suite")
    parser = argparse.ArgumentParser(description="Rooman Project - Knowledge Base only")
    parser.add_argument("query", nargs="?", default=None, help="Query the knowledge base")
    parser.add_argument("--interactive", action="store_true", help="Start interactive Knowledge Base mode")
    parser.add_argument("--add", nargs="+", help="Add files to the knowledge base (paths). Supported: .pdf, .txt, .docx")
    args = parser.parse_args()

    # Only Knowledge Base agent is exposed now
    try:
        # If files are provided with --add, copy them into the docs directory before indexing
        docs_dir = Path("data/company_docs")
        docs_dir.mkdir(parents=True, exist_ok=True)
        if args.add:
            import shutil
            for p in args.add:
                src = Path(p)
                if not src.exists():
                    console.print(f"[bold red]Warning:[/bold red] File not found: {p}")
                    continue
                if src.suffix.lower() not in {".pdf", ".txt", ".docx"}:
                    console.print(f"[bold yellow]Skipping unsupported file type:[/bold yellow] {src.name}")
                    continue
                dest = docs_dir / src.name
                try:
                    shutil.copy2(str(src), str(dest))
                    console.print(f"[bold green]Added:[/bold green] {dest}")
                except Exception as e:
                    console.print(f"[bold red]Failed to add {src}:[/bold red] {e}")

        agent = KnowledgeBaseAgent()
        if args.interactive or not args.query:
            console.print("[bold green]Knowledge Base interactive mode. Type a question or 'exit' to quit.[/bold green]")
            try:
                while True:
                    q = input("Question > ").strip()
                    if not q:
                        continue
                    if q.lower() in {"exit", "quit"}:
                        console.print("[bold yellow]Exiting interactive mode.[/bold yellow]")
                        break

                    answer_text = agent.ask(q)
                    console.print("Answer:")
                    console.print(answer_text)
                    console.print()
            except (KeyboardInterrupt, EOFError):
                console.print("\n[bold yellow]Exited interactive mode.[/bold yellow]")
        else:
            console.print("Searching...\n")
            console.print("Convert to Embedding")
            console.print("Search Similar Chunks")
            console.print("Retrieve Top Results")
            console.print("Generate Answer\n")
            answer_text = agent.ask(args.query)
            console.print("Answer:")
            console.print(answer_text)

    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {e}")

if __name__ == "__main__":
    main()
