from agent import run_agent

result = run_agent(
    "How many letter 's' are in 'Mississippi', and what's that number squared?",
    verbose=True,
)

print(f"\n[FINAL] {result['final_text']}")