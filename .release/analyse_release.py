from __future__ import annotations

from datetime import datetime, timedelta
from pathlib import Path
import subprocess
from typing import Dict, List, Set, Tuple


def parse_release_todo(todo_file: Path) -> Dict[str, List[str]]:
    """
    Parse `docs/release-todo.md` and return a mapping
    of chapter name -> list of open project names (checkbox `- [ ]`).
    """
    chapters: Dict[str, List[str]] = {}

    if not todo_file.exists():
        return chapters

    lines = todo_file.read_text(encoding="utf-8").splitlines()
    current_chapter: str | None = None

    for raw_line in lines:
        line = raw_line.rstrip()

        if line.startswith("## "):
            current_chapter = line[3:].strip()
            chapters.setdefault(current_chapter, [])
            continue

        if current_chapter is None:
            continue

        # Expect lines like "- [ ] project-name" or "- [x] project-name"
        if line.startswith("- [") and "]" in line:
            # `- [ ]` -> status is at index 3, only a space means "open"
            if len(line) >= 5 and line[3] == " ":
                after_bracket = line.split("]", 1)[1].strip()
                if after_bracket:
                    chapters[current_chapter].append(after_bracket)

    return chapters


def collect_git_summary(repo_path: Path, since: datetime) -> List[str]:
    """
    Run `git log` in the given repo to collect changes since `since`.
    Returns a list of markdown-formatted lines.
    """
    if not repo_path.exists():
        return [f"_Repository-Pfad nicht gefunden: `{repo_path}`_"]

    if not (repo_path / ".git").is_dir():
        return [f"_Kein Git-Repository unter `{repo_path}` gefunden._"]

    since_str = since.isoformat(sep=" ", timespec="seconds")

    try:
        result = subprocess.run(
            [
                "git",
                "log",
                f"--since={since_str}",
                "--oneline",
                "--decorate=short",
                "--no-merges",
            ],
            cwd=str(repo_path),
            check=False,
            capture_output=True,
            text=True,
        )
    except FileNotFoundError:
        return ["`git` konnte nicht ausgeführt werden (nicht installiert?)."]

    if result.returncode != 0:
        stderr = (result.stderr or "").strip()
        stdout = (result.stdout or "").strip()
        message = stderr or stdout or "Unbekannter Fehler beim Ausführen von git log."
        return [
            "_Fehler beim Ausführen von `git log`:_",
            "",
            "```",
            message,
            "```",
        ]

    lines = [ln.strip() for ln in result.stdout.splitlines() if ln.strip()]

    if not lines:
        return ["_Keine Änderungen in den letzten 7 Tagen._"]

    return [f"- {ln}" for ln in lines]


def check_off_analysed_projects(todo_file: Path, processed: Set[Tuple[str, str]]) -> None:
    """
    In release-todo.md alle analysierten Projekte abhaken: `- [ ]` -> `- [x]`
    für jedes (chapter, project) in processed.
    """
    if not processed or not todo_file.exists():
        return
    lines = todo_file.read_text(encoding="utf-8").splitlines()
    current_chapter: str | None = None
    new_lines: List[str] = []
    for raw_line in lines:
        line = raw_line.rstrip()
        if line.startswith("## "):
            current_chapter = line[3:].strip()
            new_lines.append(raw_line)
            continue
        if current_chapter is None:
            new_lines.append(raw_line)
            continue
        if line.startswith("- [ ]") and "]" in line:
            project_name = line.split("]", 1)[1].strip()
            if project_name and (current_chapter, project_name) in processed:
                new_lines.append(raw_line.replace("- [ ]", "- [x]", 1))
                continue
        else:
            new_lines.append(raw_line)
    todo_file.write_text("\n".join(new_lines) + "\n", encoding="utf-8")


def main() -> None:
    script_dir = Path(__file__).resolve().parent
    project_root = script_dir.parent
    workspace_dir = project_root / "workspace"
    docs_dir = project_root / "docs"

    docs_dir.mkdir(parents=True, exist_ok=True)

    todo_file = docs_dir / "release-todo.md"
    output_file = docs_dir / "release-analysis.md"

    chapters = parse_release_todo(todo_file)
    processed: Set[Tuple[str, str]] = set()

    since = datetime.now() - timedelta(days=7)

    lines: List[str] = []
    lines.append("# Release-Analyse")
    lines.append("")
    lines.append(f"Zeitraum: Änderungen seit {since.date().isoformat()}")
    lines.append("")

    if not chapters:
        lines.append("_Keine offenen Projekte in `release-todo.md` gefunden._")
    else:
        for chapter, projects in sorted(chapters.items(), key=lambda item: item[0].lower()):
            lines.append(f"## {chapter}")
            lines.append("")

            if not projects:
                lines.append("_Keine offenen Projekte in diesem Kapitel._")
                lines.append("")
                continue

            for project in sorted(projects, key=lambda s: s.lower()):
                processed.add((chapter, project))
                repo_path = workspace_dir / chapter / project
                lines.append(f"### {project}")
                lines.append("")
                lines.extend(collect_git_summary(repo_path, since))
                lines.append("")

    output_file.write_text("\n".join(lines) + "\n", encoding="utf-8")
    check_off_analysed_projects(todo_file, processed)
    print(f"Release-Analyse erstellt: {output_file}")
    if processed:
        print(f"Abgehakt in release-todo.md: {len(processed)} Projekt(e)")


if __name__ == "__main__":
    main()

