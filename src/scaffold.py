#!/usr/bin/env python3
"""Quick Project Scaffolder - Generate project boilerplate from templates.
Usage: python scaffold.py <project-name> [--type python|web|cli] [--git]
"""
import os, sys, subprocess
from pathlib import Path
import argparse

TEMPLATES = {
    "python": {
        "README.md": "# {name}\n\n## Description\n\n## Installation\n```bash\npip install -r requirements.txt\n```\n\n## Usage\n```bash\npython main.py\n```\n",
        "main.py": "#!/usr/bin/env python3\n\n\ndef main():\n    print(\"Hello from {name}!\")\n\n\nif __name__ == \"__main__\":\n    main()\n",
        "requirements.txt": "# Add your dependencies here\n",
        ".gitignore": "__pycache__/\n*.pyc\n.env\nvenv/\n.venv/\n*.egg-info/\ndist/\nbuild/\n",
        "tests/__init__.py": "",
        "tests/test_main.py": "import pytest\n\n\ndef test_placeholder():\n    assert True\n",
    },
    "web": {
        "README.md": "# {name}\n\n## Description\n\n## Getting Started\n```bash\nnpm install\nnpm run dev\n```\n",
        "index.html": "<!DOCTYPE html>\n<html lang=\"en\">\n<head>\n  <meta charset=\"UTF-8\">\n  <meta name=\"viewport\" content=\"width=device-width, initial-scale=1.0\">\n  <title>{name}</title>\n  <link rel=\"stylesheet\" href=\"style.css\">\n</head>\n<body>\n  <h1>{name}</h1>\n  <script src=\"script.js\"></script>\n</body>\n</html>\n",
        "style.css": "* { margin: 0; padding: 0; box-sizing: border-box; }\nbody {\n  font-family: -apple-system, sans-serif;\n  min-height: 100vh;\n  display: flex;\n  align-items: center;\n  justify-content: center;\n  background: #0a0a0f;\n  color: #fff;\n}\n",
        "script.js": "console.log('{name} loaded!');\n",
        ".gitignore": "node_modules/\n.env\ndist/\n",
    },
    "cli": {
        "README.md": "# {name}\n\nA CLI tool built with Python.\n\n## Install\n```bash\npip install -e .\n```\n\n## Usage\n```bash\n{name} --help\n```\n",
        "setup.py": "from setuptools import setup, find_packages\n\nsetup(\n    name=\"{name}\",\n    version=\"0.1.0\",\n    packages=find_packages(),\n    install_requires=[\"click\"],\n    entry_points={{\n        \"console_scripts\": [\n            \"{name}={name}.cli:main\",\n        ],\n    }},\n)\n",
        "{name}/__init__.py": "",
        "{name}/cli.py": "import click\n\n\n@click.group()\ndef cli():\n    \"\"\"{name} - CLI tool\"\"\"\n    pass\n\n\n@cli.command()\ndef hello():\n    \"\"\"Say hello\"\"\"\n    click.echo(\"Hello from {name}!\")\n\n\ndef main():\n    cli()\n\n\nif __name__ == \"__main__\":\n    main()\n",
        ".gitignore": "__pycache__/\n*.pyc\n*.egg-info/\ndist/\nbuild/\n*.egg\n",
    },
}

def main():
    parser = argparse.ArgumentParser(description="Scaffold a new project")
    parser.add_argument("name", help="Project name")
    parser.add_argument("--type", choices=list(TEMPLATES.keys()), default="python", help="Project type")
    parser.add_argument("--git", action="store_true", help="Initialize git repo")
    
    args = parser.parse_args()
    project_dir = Path.cwd() / args.name
    
    if project_dir.exists():
        print(f"Directory '{args.name}' already exists")
        return
    
    print(f"\nCreating {args.type} project: {args.name}")
    print("=" * 50)
    
    for filepath, content in TEMPLATES[args.type].items():
        fp = filepath.replace("{name}", args.name)
        full_path = project_dir / fp
        full_path.parent.mkdir(parents=True, exist_ok=True)
        
        formatted = content.replace("{name}", args.name)
        full_path.write_text(formatted)
        print(f"  + Created: {fp}")
    
    print(f"\nProject '{args.name}' scaffolded at {project_dir}")
    
    if args.git:
        try:
            subprocess.run(["git", "init"], cwd=project_dir, capture_output=True)
            subprocess.run(["git", "add", "."], cwd=project_dir, capture_output=True)
            subprocess.run(["git", "commit", "-m", "Initial commit"], cwd=project_dir, capture_output=True)
            print("  + Git repo initialized")
        except Exception as e:
            print(f"  ! Git init failed: {e}")

if __name__ == "__main__":
    main()
