#!/usr/bin/env python3
"""
GitLab Project Cloner
=====================

A simple command-line tool to clone all projects from a GitLab instance
with read-only access using a personal access token.

Usage:
    python main.py

The projects will be cloned into the 'workspace' directory.
"""

import os
import sys
import subprocess
import argparse
import json
import requests


def get_gitlab_token():
    """Reads the GitLab token from the GITLAB_TOKEN environment variable."""
    token = os.environ.get("GITLAB_TOKEN")
    if not token:
        print("Error: GITLAB_TOKEN environment variable not set.")
        print(
            "Please set the GITLAB_TOKEN environment variable with your GitLab read-only token."
        )
        sys.exit(1)
    return token


def get_gitlab_api_url():
    """Returns the GitLab API URL."""
    return "https://gitlab.cta-observatory.org/api/v4"


def get_group_id(group_name, token):
    """Get the group ID for a given group name."""
    api_url = get_gitlab_api_url()
    headers = {"PRIVATE-TOKEN": token}

    # Search for the group by name
    params = {"search": group_name}
    response = requests.get(f"{api_url}/groups", headers=headers, params=params)

    if response.status_code == 200:
        groups = response.json()
        for group in groups:
            if group["full_path"] == group_name:
                return group["id"]
    else:
        print(f"Error getting group ID: {response.status_code} - {response.text}")
        sys.exit(1)

    print(f"Group '{group_name}' not found")
    sys.exit(1)


def get_projects_recursive(group_id, token, visited_groups=None):
    """Recursively gets all projects from groups and subgroups."""
    if visited_groups is None:
        visited_groups = set()

    if group_id in visited_groups:
        return []

    visited_groups.add(group_id)

    # Get projects from current group
    api_url = get_gitlab_api_url()
    headers = {"PRIVATE-TOKEN": token}

    # Get projects from group
    projects = []
    page = 1

    while True:
        params = {"per_page": 100, "page": page}
        response = requests.get(
            f"{api_url}/groups/{group_id}/projects", headers=headers, params=params
        )

        if response.status_code != 200:
            print(f"Error fetching projects: {response.status_code} - {response.text}")
            break

        group_projects = response.json()

        # Add projects from this page
        for project in group_projects:
            projects.append(
                {
                    "name": project["name"],
                    "http_url_to_repo": project["http_url_to_repo"],
                    "path_with_namespace": project["path_with_namespace"],
                }
            )

        # Check if there are more pages
        if len(group_projects) < 100:
            break

        page += 1

    # Get subgroups
    subgroups = []
    page = 1

    while True:
        params = {"per_page": 100, "page": page}
        response = requests.get(
            f"{api_url}/groups/{group_id}/subgroups", headers=headers, params=params
        )

        if response.status_code != 200:
            print(f"Error fetching subgroups: {response.status_code} - {response.text}")
            break

        group_subgroups = response.json()

        # Add subgroups from this page
        for subgroup in group_subgroups:
            subgroups.append(subgroup)

        # Check if there are more pages
        if len(group_subgroups) < 100:
            break

        page += 1

    # Recursively get projects from subgroups
    for subgroup in subgroups:
        subprojects = get_projects_recursive(subgroup["id"], token, visited_groups)
        projects.extend(subprojects)

    return projects


def clone_project(project_url, project_path):
    """Clones or updates a Git repository."""
    # Ersetze http/https URL mit einem Token-basierten Zugang
    if project_url.startswith("http://"):
        project_url = project_url.replace(
            "http://", f"http://oauth2:{os.environ.get('GITLAB_TOKEN')}@"
        )
    elif project_url.startswith("https://"):
        project_url = project_url.replace(
            "https://", f"https://oauth2:{os.environ.get('GITLAB_TOKEN')}@"
        )

    if os.path.exists(project_path):
        # Update existing repository
        print(f"Updating {project_path}")
        subprocess.run(["git", "fetch", "--all"], cwd=project_path, check=True)
        subprocess.run(["git", "pull", "--all"], cwd=project_path, check=True)
    else:
        # Clone new repository
        print(f"Cloning {project_url} to {project_path}")
        subprocess.run(["git", "clone", project_url, project_path], check=True)

    # Get all branches
    print(f"Fetching all branches for {project_path}")
    subprocess.run(["git", "fetch", "--all"], cwd=project_path, check=True)


def main():
    # Get token from environment variable
    token = get_gitlab_token()

    # Define target group
    target_group = "cta-computing/on-site-ict/operations-infrastructure"

    # Get group ID
    group_id = get_group_id(target_group, token)

    # Get all projects recursively
    projects = get_projects_recursive(group_id, token)

    # Process each project
    for project in projects:
        project_name = project["name"]
        project_url = project["http_url_to_repo"]

        # Remove the 'cta-computing/on-site-ict/operations-infrastructure' prefix from the path
        path_with_namespace = project["path_with_namespace"]
        if path_with_namespace.startswith(
            "cta-computing/on-site-ict/operations-infrastructure/"
        ):
            path_with_namespace = path_with_namespace.replace(
                "cta-computing/on-site-ict/operations-infrastructure/", ""
            )

        project_path = os.path.join("workspace", path_with_namespace)

        # Create directory structure
        os.makedirs(os.path.dirname(project_path), exist_ok=True)

        clone_project(project_url, project_path)


if __name__ == "__main__":
    main()
