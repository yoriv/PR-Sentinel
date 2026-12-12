
from github_tools import (
    get_repository,
    get_pr_metadata,
    get_changed_files,
    read_file_context,
)

repo = get_repository()

# Find open pull requests
pull_requests = list(repo.get_pulls(state="open"))

if not pull_requests:
    print("No open pull requests found.")
    print("Create a test PR on GitHub first.")
    raise SystemExit(0)

# Select the first open PR
pr_number = pull_requests[0].number

print(f"\nInspecting PR #{pr_number}")

# Get PR metadata
metadata = get_pr_metadata(pr_number)

print("\n--- PR METADATA ---")
print("Title:", metadata["title"])
print("Author:", metadata["author"])
print("Base branch:", metadata["base_branch"])
print("Head branch:", metadata["head_branch"])

# Get changed files
files = get_changed_files(pr_number)

print("\n--- CHANGED FILES ---")

for file in files:
    print("\nFile:", file["filename"])
    print("Status:", file["status"])
    print("Additions:", file["additions"])
    print("Deletions:", file["deletions"])
    print("Diff:")
    print(file["patch"][:2000] if file["patch"] else "No patch available")

# Read context from the PR's actual head commit
pr = repo.get_pull(pr_number)

if files:
    filename = files[0]["filename"]

    context = read_file_context(
        filename,
        pr.head.sha
    )

    print("\n--- FILE CONTEXT ---")
    print(context[:2000] if context else "Context unavailable")

print("\nPR retrieval test completed!")
