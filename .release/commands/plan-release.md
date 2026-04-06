---
description: Release-Todo-Liste aus workspace/ Git-Repos generieren
---

# Release-Todo-Liste generieren

Dieses Kommando ruft das Python-Skript `.release/plan_release.py` auf.
Das Skript durchsucht das Verzeichnis `workspace/` nach Git-Repositories und erzeugt daraus eine Markdown-Datei `docs/release-todo.md` **im Projekt-Root (also `./docs/release-todo.md`, nicht in `.release/docs/`)** mit einer gruppierten Todo-Liste.

## Verhalten

- **Scan**: Alle Unterverzeichnisse von `workspace/` werden dynamisch durchsucht.
- **Filter**: Es werden nur Verzeichnisse berücksichtigt, die einen `.git`-Ordner enthalten.
- **Ausgabe**: In `docs/release-todo.md` im Projekt-`docs/`-Verzeichnis wird erstellt:
  - eine Überschrift mit Datum (`Erstellt am: YYYY-MM-DD`)
  - für jedes Unterverzeichnis ein Kapitel `## <verzeichnisname>`
  - darunter Checkboxen im Format `- [ ] <projektname>` für jedes gefundene Git-Repo
- **Fehlender Workspace**: Wenn `workspace/` nicht existiert, wird ein entsprechender Hinweis in die Datei geschrieben.

## Nutzung

Ausführen z.B. mit:

```bash
python3 .release/plan_release.py
```
