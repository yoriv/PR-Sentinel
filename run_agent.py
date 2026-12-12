from agent import build_agent

agent = build_agent()

result = agent.invoke({
    "pr_number": 1
})

print("\n--- PR-SENTINEL RESULT ---")
print("Status:", result.get("status"))
print("Findings:", result.get("final_findings", []))