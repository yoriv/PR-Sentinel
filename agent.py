
from langgraph.graph import StateGraph, END

from schemas import AgentState
from github_tools import (
    get_pr_metadata,
    get_changed_files,
    get_pr_diff,
    read_file_context,
)
from scanners import scan_file


# -----------------------------------------
# NODE 1: FETCH PULL REQUEST
# -----------------------------------------

def fetch_pr_node(state: AgentState):
    print("\n[PR-Sentinel] Fetching pull request...")

    pr_number = state["pr_number"]

    metadata = get_pr_metadata(pr_number)
    files = get_changed_files(pr_number)
    diff = get_pr_diff(pr_number)

    print(f"[PR-Sentinel] PR #{pr_number}: {metadata['title']}")
    print(f"[PR-Sentinel] Changed files: {len(files)}")

    return {
        "metadata": metadata,
        "changed_files": files,
        "diff": diff,
    }


# -----------------------------------------
# NODE 2: TRIAGE
# -----------------------------------------

def triage_node(state: AgentState):
    print("\n[PR-Sentinel] Running triage...")

    files = state["changed_files"]

    code_extensions = (
        ".py", ".js", ".ts", ".jsx", ".tsx",
        ".java", ".cpp", ".c", ".go", ".rs"
    )

    code_files = [
        file for file in files
        if file["filename"].lower().endswith(code_extensions)
    ]

    if not code_files:
        print("[PR-Sentinel] No supported code changes found.")

        return {
            "status": "skip_review"
        }

    print(
        f"[PR-Sentinel] Found {len(code_files)} "
        "supported code files."
    )

    return {
        "status": "review_required"
    }


# -----------------------------------------
# NODE 3: SECURITY SCANNER
# -----------------------------------------

def security_node(state: AgentState):
    print("\n[PR-Sentinel] Running security scanner...")

    findings = []

    branch = state["metadata"]["head_branch"]

    for file in state["changed_files"]:

        filename = file["filename"]

        if not filename.lower().endswith(".py"):
            continue

        print(f"[Scanner] Inspecting {filename}")

        content = read_file_context(
            filename,
            branch
        )

        if content is None:
            print(f"[Scanner] Could not read {filename}")
            continue

        file_findings = scan_file(
            filename,
            content
        )

        findings.extend(file_findings)

        print(
            f"[Scanner] Found {len(file_findings)} "
            f"potential issues in {filename}"
        )

    print(
        f"[PR-Sentinel] Total security findings: "
        f"{len(findings)}"
    )

    return {
        "security_findings": findings
    }


# -----------------------------------------
# NODE 4: REFLECTION / DEDUPLICATION
# -----------------------------------------

def reflection_node(state: AgentState):
    print("\n[PR-Sentinel] Filtering findings...")

    findings = state.get(
        "security_findings",
        []
    )

    unique_findings = []
    seen = set()

    for finding in findings:

        key = (
            finding["rule_id"],
            finding["file_path"],
            finding["line_number"],
        )

        if key in seen:
            continue

        seen.add(key)
        unique_findings.append(finding)

    print(
        f"[PR-Sentinel] Final findings: "
        f"{len(unique_findings)}"
    )

    return {
        "final_findings": unique_findings
    }


# -----------------------------------------
# ROUTING
# -----------------------------------------

def route_after_triage(state: AgentState):
    if state["status"] == "review_required":
        return "security"

    return "end"


# -----------------------------------------
# BUILD LANGGRAPH AGENT
# -----------------------------------------

def build_agent():

    graph = StateGraph(AgentState)

    graph.add_node(
        "fetch_pr",
        fetch_pr_node
    )

    graph.add_node(
        "triage",
        triage_node
    )

    graph.add_node(
        "security",
        security_node
    )

    graph.add_node(
        "reflection",
        reflection_node
    )

    graph.set_entry_point("fetch_pr")

    graph.add_edge(
        "fetch_pr",
        "triage"
    )

    graph.add_conditional_edges(
        "triage",
        route_after_triage,
        {
            "security": "security",
            "end": END,
        }
    )

    graph.add_edge(
        "security",
        "reflection"
    )

    graph.add_edge(
        "reflection",
        END
    )

    return graph.compile()
