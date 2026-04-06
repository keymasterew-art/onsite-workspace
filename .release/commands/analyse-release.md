---
description: Release-Änderungen analysieren (7 Tage, Statistik, Sicherheit, Änderungstypen)
---

## Release-Änderungen analysieren

**Bei Ausführung dieses Kommandos:**

**Allgemeine Regel zu Kapiteln/Abschnitten:** Es dürfen **keine** Abschnitte (weder `##`-Kapitel noch `###`-Projekt-Unterabschnitte) erzeugt oder beibehalten werden, deren einziger Inhalt „Keine Änderungen in den letzten 7 Tagen.“ oder sinngemäß dasselbe ist. Solche Abschnitte **komplett weglassen** – also weder anlegen noch in der bestehenden Datei stehen lassen. Jedes Kapitel bzw. jeder Projekt-Abschnitt muss echte Informationen enthalten, sonst wird er nicht geschrieben.

1. **Skript ausführen**: `python3 .release/analyse_release.py` (vom Projekt-Root). Das Skript liest `docs/release-todo.md`, analysiert die Git-Änderungen der letzten 7 Tage in `workspace/<kapitel>/<projekt>/`, schreibt `docs/release-analysis.md` und hakt die analysierten Projekte in `release-todo.md` ab. **Anschließend in `docs/release-analysis.md` alle Abschnitte (`##`-Kapitel oder `###`-Projekt) entfernen, deren einziger Inhalt „Keine Änderungen in den letzten 7 Tagen.“ (oder sinngemäß) ist.** Ein `##`-Kapitel, das nach dem Entfernen keine `###`-Projekte mehr enthält, ebenfalls komplett streichen.

2. **Statistik-Tabelle**: Erstelle für jedes analysierte Projekt die Git-Statistik (siehe unten). **Nur wenn es analysierte Projekte mit Daten gibt**: Füge **ganz am Anfang** von `docs/release-analysis.md` – direkt nach der Überschrift – einen Abschnitt **„Statistik“** mit einer Tabelle ein. Spalten z. B.: Projekt, Commits, geänderte Dateien, Zeilen hinzugefügt, Zeilen entfernt, beteiligte Branches, Autoren. **In die Tabelle nur Zeilen aufnehmen, bei denen mindestens einer der Werte (Commits, Dateien, + Zeilen, − Zeilen, Autoren) größer als 0 ist.** Am Ende eine Zeile mit den Gesamtsummen (nur wenn mindestens eine Projektzeile existiert).

3. **Sicherheitsprüfung**: Führe für jedes analysierte Projekt unter `workspace/<kapitel>/<projekt>/` die Prüfungen aus (siehe unten). **Nur wenn etwas Relevantes gefunden wurde** (Verdacht auf Tokens/Passwörter in Commits, CVEs in Python-Paketen oder Ansible-Collections/Rollen), einen Abschnitt **„Sicherheitsprüfung“** in `docs/release-analysis.md` anlegen und die Ergebnisse eintragen – mit Projekt, Fundstelle und ggf. Handlungsempfehlung. **Wenn nichts Auffälliges gefunden wurde, keinen Sicherheits-Abschnitt erzeugen.**

4. **Änderungstypen kategorisieren**: Analysiere die Commit-Messages und Änderungen in `docs/release-analysis.md` und ordne sie Kategorien zu (siehe unten). **Nur wenn es kategorisierbare Änderungen gibt**: Einen Abschnitt **„Änderungstypen“** in `docs/release-analysis.md` anlegen und das Ergebnis eintragen – pro Projekt oder pro Commit, je nach Übersichtlichkeit. Typische Kategorien: Bugfixes, Architektur-Änderungen, Performance-Optimierungen, Refactoring, neue Features, Dokumentation, Konfiguration, Abhängigkeiten/Dependencies. **Wenn keine Änderungen kategorisiert werden können, keinen Änderungstypen-Abschnitt erzeugen.**

5. **Zusammenfassung erstellen**: Lies `docs/release-analysis.md`. **Nur wenn die Analyse andere Inhalte enthält** (Statistik, Sicherheit, Änderungstypen oder Detail-Listen): Einen Abschnitt **„Zusammenfassung“** direkt unter der Überschrift einfügen – vor dem Zeitraum und den Detail-Listen –, die Änderungen in eigenen Worten zusammenfassen (Was wurde wo geändert? Welche Themen? Welche Muster?) und die aktualisierte Datei speichern. **Wenn die Analyse keine anderen Inhalte hat, keinen Zusammenfassungs-Abschnitt erzeugen.**

6. **Projektzusammenfassungen**: Für jedes Projekt in `docs/release-analysis.md` soll eine detaillierte Zusammenfassung der Änderungen erstellt werden, die nicht nur die Commits mit Hash auflistet, sondern auch erklärende Beschreibungen der Änderungen enthält. Diese Zusammenfassung sollte:
   - Die wichtigsten Änderungen pro Projekt darstellen
   - Den Zweck und die Auswirkungen der Änderungen erklären
   - Eine strukturierte Darstellung mit Titel "Zusammenfassung" und "Änderungen" bieten
   - Die Änderungen nach Themen kategorisieren (z.B. Sicherheit, Netzwerk, Backups, Konfiguration)
   - Für jedes Projekt eine Übersicht über die Commit-Hashes und deren Beschreibungen enthalten

7. **Struktur der Projektdetails**: Die Projektinformationen sollen folgendermaßen strukturiert sein:
   ```
   ### Projektname
   
   **Zusammenfassung:** [Kurze Beschreibung der Hauptänderungen und deren Zweck]
   
   **Änderungen:**
   - Commit-Hash (Beschreibung der Änderung)
   - Commit-Hash (Beschreibung der Änderung)
   ```

### Skript-Verhalten (Referenz)

- Input: `docs/release-todo.md` mit `## <kapitel>` und `- [ ] <projekt>`; nur offene Checkboxen werden analysiert.
- Workspace: `workspace/<kapitel>/<projekt>/` pro Projekt.
- Nach der Analyse: Analysierte Projekte werden auf `- [x]` gesetzt.

---

### Statistik – Vorgehen

**Ziel**: Eine Übersichtstabelle mit Kennzahlen zu allen Änderungen im Zeitraum (7 Tage).

**Git-Befehle** (jeweils im Projektverzeichnis `workspace/<kapitel>/<projekt>/`, Zeitraum: `--since="7 days ago"`):

- **Commits**: `git rev-list --count HEAD --since="7 days ago" --no-merges`
- **Geänderte Dateien, Zeilen +/-**: `git log --since="7 days ago" --shortstat --no-merges` – pro Commit erscheint „X files changed, Y insertions(+), Z deletions(-)“. Werte pro Projekt summieren.
- **Zeilen einzeln** (falls nötig): `git log --since="7 days ago" --numstat --no-merges` mit awk summieren (add=$1, del=$2).
- **Beteiligte Branches**: Branches mit Commits im Zeitraum – z. B. `git for-each-ref --format='%(refname:short)' refs/heads` durchgehen und mit `git rev-list -n1 --since="7 days ago" <branch>` prüfen, ob der Branch Commits hat.
- **Autoren**: `git log --since="7 days ago" --format='%aN' --no-merges | sort -u | wc -l` für die Anzahl; `git shortlog -sn --since="7 days ago" --no-merges` für Commit-Zählung pro Autor.

**Tabellenformat** (Beispiel): Nur Zeilen mit mindestens einem Wert > 0 aufnehmen (Projektzeilen mit lauter Nullen weglassen). Gesamtzeile nur, wenn mindestens eine Projektzeile in der Tabelle steht.

```markdown
## Statistik

| Projekt | Commits | Dateien | + Zeilen | − Zeilen | Branches | Autoren |
|---------|---------|---------|----------|----------|----------|---------|
| apache_vhost | 6 | 12 | 340 | 28 | main | 1 |
| **Gesamt** | **6** | **12** | **340** | **28** | | **1** |
```

---

### Sicherheitsprüfung – Vorgehen

#### 1. Tokens und Passwörter in Commits

**Ziel**: Prüfen, ob im Zeitraum der letzten 7 Tage sensible Daten (API-Keys, Passwörter, Tokens) in die Commit-History gelangt sind.

**Vorgehen**:

- **Git-Diff durchsuchen**: `git log -p --since="7 days ago" --no-merges` im Projektverzeichnis ausführen. Die Ausgabe enthält alle geänderten Zeilen. Nach typischen Mustern suchen:
  - `password=`, `passwd=`, `secret=`, `api_key=`, `apikey=`, `token=`, `bearer`
  - AWS: `AKIA...` (20 Zeichen), `aws_secret_access_key`
  - GitLab/GitHub: `glpat-`, `ghp_`, `gho_`
  - Base64-ähnliche lange Strings (z. B. JWT, private Keys)
- **Ansible-spezifisch**: `vars/`-Dateien, `group_vars`, `host_vars`, `defaults/main.yml` – hier oft Klartext-Passwörter oder `vault_password`. Prüfen, ob Vault verschlüsselt ist (`$ANSIBLE_VAULT`) oder ob Klartext vorliegt.
- **Python-spezifisch**: `.env`-Dateien, `config.py`, `settings.py`, `os.environ` mit hardcodierten Werten, Strings wie `"sk-..."` (OpenAI) oder lange Hex-Strings.
- **Tools (falls vorhanden)**: `gitleaks`, `trufflehog` oder `git-secrets` – diese scannen die History automatisch. Wenn installiert, deren Ausgabe einbeziehen.

**Bewertung**: Fundstellen mit Datei, Commit-Hash und ggf. Zeilennummer dokumentieren. Bei Verdacht: Hinweis auf manuelle Prüfung und ggf. Key-Rotation.

#### 2. Bibliotheken auf bekannte Schwachstellen (Python)

**Ziel**: Prüfen, ob verwendete Python-Pakete bekannte CVEs haben.

**Vorgehen**:

- **Abhängigkeiten ermitteln**: `requirements.txt`, `pyproject.toml` oder `setup.py` im Projekt suchen.
- **Audit ausführen**:
  - `pip-audit` (empfohlen): `pip install pip-audit && pip-audit` im Projektverzeichnis oder mit `-r requirements.txt`. Listet bekannte CVEs für installierte Pakete.
  - Alternativ: `safety check` (pip install safety).
- **Auswertung**: Gefundene CVEs mit Paketname, Version und CVE-ID notieren. Schweregrad (critical, high, medium, low) berücksichtigen.

**Hinweis**: Ohne virtuelle Umgebung ggf. `pip-audit --require-hashes` oder explizit `-r requirements.txt` nutzen, um nur die Projekt-Abhängigkeiten zu prüfen.

#### 3. Bibliotheken und Collections (Ansible)

**Ziel**: Prüfen, ob verwendete Ansible-Rollen und -Collections bekannte Schwachstellen haben.

**Vorgehen**:

- **Abhängigkeiten ermitteln**: `requirements.yml`, `meta/main.yml` (role dependencies), `ansible.cfg` (Collections-Pfad).
- **Collections**: `ansible-galaxy collection list` zeigt installierte Collections. Bekannte CVEs für Ansible selbst und offizielle Collections prüfen (z. B. Red Hat Security Data, GitHub Advisory Database).
- **Rollen**: `ansible-galaxy role list` bzw. Abhängigkeiten aus `meta/main.yml`. Für verbreitete Rollen (z. B. von Galaxy) CVE-Datenbanken durchsuchen.
- **Praktisch**: Es gibt kein Standard-Tool wie `pip-audit` für Ansible. Manuell: Projekt-`requirements.yml` lesen, verwendete Collections/Rollen identifizieren und in [OSV](https://osv.dev), [GitHub Advisory](https://github.com/advisories) oder [Red Hat Security](https://access.redhat.com/security/security-advisories) nach CVEs suchen.
- **Ansible-Lint**: `ansible-lint` kann auf schlechte Praktiken hinweisen (z. B. `no_log` fehlt bei sensiblen Tasks); ergänzend nutzen.

**Bewertung**: Gefundene CVEs mit Name, Version und Quelle dokumentieren. Bei fehlenden Tools: Hinweis „Manuelle Prüfung empfohlen“ und Liste der verwendeten Collections/Rollen ausgeben.

---

### Änderungstypen – Kategorisierung

**Ziel**: Die Commits den Änderungstypen zuordnen, um Release-Notes und Risikoabschätzung zu erleichtern.

**Kategorien** (Commit-Messages und ggf. geänderte Dateien auswerten):

| Kategorie | Typische Indikatoren |
|-----------|----------------------|
| **Bugfixes** | `fix`, `bugfix`, `repair`, `correct`, „beheben“, „korrigieren“, Fehlerbeschreibungen |
| **Architektur** | `refactor`, `restructure`, Umbenennung von Modulen, neue Abstraktionen, Strukturänderungen |
| **Performance** | `optimize`, `performance`, `speed`, `cache`, „schneller“, Laufzeit-Verbesserungen |
| **Refactoring** | Code-Umstrukturierung ohne Verhaltensänderung, Clean-up, „auslagern“, „umbenennen“ |
| **Neue Features** | `add`, `implement`, `feat`, neue Funktionalität, „hinzufügen“, „einbauen“ |
| **Dokumentation** | `doc`, `readme`, `changelog`, nur `.md`/`.rst`/Kommentare |
| **Konfiguration** | `config`, `settings`, `.yml`/`.yaml`/`.toml`-Änderungen, Defaults, Variablen |
| **Abhängigkeiten** | `deps`, `requirements`, `upgrade`, Versionsbumps, neue Pakete |

**Vorgehen**: Für jedes Projekt die Commit-Liste aus der Analyse durchgehen, jeden Commit einer oder mehreren Kategorien zuordnen und das Ergebnis tabellarisch oder als Liste ausgeben (z. B. „apache_vhost: Konfiguration, Bugfixes“ oder pro Commit mit Hash).
