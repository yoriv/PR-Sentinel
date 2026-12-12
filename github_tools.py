
import os
from github import Github
from dotenv import load_dotenv

load_dotenv()


def get_github_client():
    token = os.getenv("GITHUB_TOKEN")

    if not token:
        raise ValueError("GITHUB_TOKEN is missing from .env")

    return Github(token)


def get_repository():
    client = get_github_client()

    repo_name = os.getenv("GITHUB_REPO")

    if not repo_name:
        raise ValueError("GITHUB_REPO is missing from .env")

    return client.get_repo(repo_name)


def get_pr_metadata(pr_number: int):
    repo = get_repository()
    pr = repo.get_pull(pr_number)

    return {
        "number": pr.number,
        "title": pr.title,
        "description": pr.body or "",
        "author": pr.user.login,
        "base_branch": pr.base.ref,
        "head_branch": pr.head.ref,
        "state": pr.state,
    }


def get_changed_files(pr_number: int):
    repo = get_repository()
    pr = repo.get_pull(pr_number)

    changed_files = []

    for file in pr.get_files():
        changed_files.append({
            "filename": file.filename,
            "status": file.status,
            "additions": file.additions,
            "deletions": file.deletions,
            "changes": file.changes,
            "patch": file.patch or "",
        })

    return changed_files


def get_pr_diff(pr_number: int):
    files = get_changed_files(pr_number)

    return "\n".join(
        f"FILE: {file['filename']}\n{file['patch']}"
        for file in files
    )


def read_file_context(
    filepath: str,
    branch: str
):
    repo = get_repository()

    try:
        content = repo.get_contents(
            filepath,
            ref=branch
        )

        return content.decoded_content.decode("utf-8")

    except Exception as error:
        print(f"Could not read {filepath}: {error}")
        return None
