# GitLab Project Cloner

A simple command-line tool to clone all projects from a GitLab instance
with read-only access using a personal access token.

## Usage

```bash
export GITLAB_TOKEN="your_readonly_token_here"
python main.py
```

The projects will be cloned into the 'workspace' directory.

## Features

- Clones all projects from https://gitlab.cta-observatory.org/cta-computing/on-site-ict/operations-infrastructure
- Recursively clones projects from subgroups
- Updates existing repositories instead of cloning them again
- Fetches all branches for each repository
- Ignores the workspace directory in git

## Requirements

- Python 3.x
- Git
- requests library (install with `pip install -r requirements.txt`)

## Setup

1. Create a GitLab personal access token with read permissions
2. Create a virtual environment (recommended):
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Export the token as an environment variable:
   ```bash
   export GITLAB_TOKEN="your_token_here"
   ```
5. Run the tool:
   ```bash
   python main.py
   ```

## Security Checking

This repository also includes a security checker tool (`security-checker.py`) that can analyze projects for security vulnerabilities:

```bash
python security-checker.py [directory] [-o output-file]
```

The security checker scans for:
- Hardcoded secrets (API keys, passwords, tokens)
- Insecure dependency usage
- Common security vulnerability patterns
- Potential exposure of sensitive information

## Directory Structure

- `main.py` - Main script
- `security-checker.py` - Security checking tool
- `requirements.txt` - Python dependencies
- `workspace/` - Directory where projects are cloned (ignored by git)
- `.gitignore` - Ignores the workspace directory