
import os
from dotenv import load_dotenv
from github import Github, GithubException

load_dotenv()

token = os.getenv("GITHUB_TOKEN")
repo_name = os.getenv("GITHUB_REPO")

if not token or not repo_name:
    raise ValueError("Missing GITHUB_TOKEN or GITHUB_REPO in .env")

try:
    # Connect to GitHub
    client = Github(token)

    # Verify authentication
    user = client.get_user()

    print("GitHub authentication: SUCCESS")
    print("Authenticated account:", user.login)

    # Verify repository access
    repo = client.get_repo(repo_name)

    print("Repository access: SUCCESS")
    print("Repository:", repo.full_name)
    print("Default branch:", repo.default_branch)
    print("Private repository:", repo.private)

    # Check permissions
    permissions = repo.permissions

    print("\nRepository permissions:")
    print("Read:", permissions.pull)
    print("Write:", permissions.push)
    print("Admin:", permissions.admin)

    print("\nPR-Sentinel GitHub connection verified!")

    client.close()

except GithubException as error:
    print("GitHub API error:", error.status)
    print(error.data)

except Exception as error:
    print("Connection failed:", error)
