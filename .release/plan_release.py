#!/usr/bin/env python3

import os
from datetime import date
from typing import Dict, List


PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORKSPACE_DIR = os.path.join(PROJECT_ROOT, "workspace")
DOCS_DIR = os.path.join(PROJECT_ROOT, "docs")
OUTPUT_FILE = os.path.join(DOCS_DIR, "release-todo.md")


def find_git_repos_by_chapter(workspace_dir: str) -> Dict[str, List[str]]:
    """
    Scan `workspace/` for Git repositories grouped by first-level directory.

    Expected layout (aligned with analyse-release description):
      workspace/<kapitel>/<projekt>/.git
    """
    chapters: Dict[str, List[str]] = {}

    if not os.path.isdir(workspace_dir):
        return chapters

    for chapter_name in sorted(os.listdir(workspace_dir)):
        chapter_path = os.path.join(workspace_dir, chapter_name)
        if not os.path.isdir(chapter_path):
            continue

        projects: List[str] = []
        for project_name in sorted(os.listdir(chapter_path)):
            project_path = os.path.join(chapter_path, project_name)
            if not os.path.isdir(project_path):
                continue

            git_dir = os.path.join(project_path, ".git")
            if os.path.isdir(git_dir):
                projects.append(project_name)

        if projects:
            chapters[chapter_name] = projects

    return chapters


def write_release_todo(
    output_file: str,
    chapters: Dict[str, List[str]],
    workspace_exists: bool,
) -> None:
    """Write the grouped release todo list to `docs/release-todo.md`."""
    os.makedirs(os.path.dirname(output_file), exist_ok=True)

    lines: List[str] = []
    lines.append("# Release-Todo-Liste")
    lines.append("")
    lines.append(f"Erstellt am: {date.today().isoformat()}")
    lines.append("")

    if not workspace_exists:
        lines.append("Hinweis: Verzeichnis `workspace/` wurde nicht gefunden.")
    elif not chapters:
        # Workspace existiert, aber keine Git-Repositories gefunden
        lines.append(
            "Hinweis: In `workspace/` wurden keine Git-Repositories gefunden."
        )
    else:
        for chapter_name in sorted(chapters.keys()):
            projects = chapters[chapter_name]
            if not projects:
                continue

            lines.append(f"## {chapter_name}")
            lines.append("")
            for project_name in projects:
                lines.append(f"- [ ] {project_name}")
            lines.append("")

    content = "\n".join(lines).rstrip() + "\n"
    with open(output_file, "w", encoding="utf-8") as f:
        f.write(content)


def main() -> None:
    workspace_exists = os.path.isdir(WORKSPACE_DIR)
    chapters = find_git_repos_by_chapter(WORKSPACE_DIR) if workspace_exists else {}
    write_release_todo(OUTPUT_FILE, chapters, workspace_exists)


if __name__ == "__main__":
    main()

from pathlib import Path
from datetime import date


def main() -> None:
    script_dir = Path(__file__).resolve().parent
    project_root = script_dir.parent
    workspace_dir = project_root / "workspace"
    docs_dir = project_root / "docs"
    output_file = docs_dir / "release-todo.md"

    docs_dir.mkdir(parents=True, exist_ok=True)

    lines: list[str] = []
    lines.append("# Release Todo-Liste")
    lines.append("")
    lines.append(f"Erstellt am: {date.today().isoformat()}")
    lines.append("")

    if not workspace_dir.exists() or not workspace_dir.is_dir():
        lines.append("Hinweis: Das Verzeichnis `workspace/` wurde nicht gefunden.")
    else:
        subdirs = sorted(
            (d for d in workspace_dir.iterdir() if d.is_dir()),
            key=lambda p: p.name.lower(),
        )

        for subdir in subdirs:
            projects = [
                child.name
                for child in subdir.iterdir()
                if child.is_dir() and (child / ".git").is_dir()
            ]

            lines.append(f"## {subdir.name}")
            lines.append("")

            if not projects:
                lines.append("_Keine Git-Repositories gefunden._")
                lines.append("")
                continue

            for name in sorted(projects, key=lambda s: s.lower()):
                lines.append(f"- [ ] {name}")
            lines.append("")

    output_file.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Workspace-Todo-Liste aktualisiert: {output_file}")


if __name__ == "__main__":
    main()

