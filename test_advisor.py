from simulation.grid import GridSimulation

sim = GridSimulation()
print("Running simulation and triggering Grid Advisor...")
history = sim.run(steps=288)

if sim.advisor and sim.advisor.explanation_log:
    print("\n--- ADVISOR EXPLANATIONS ---")
    for log in sim.advisor.explanation_log:
        print(f"Hour: {log['hour']:.2f}")
        print(f"Action: {log['action']}")
        print(f"Explanation:\n{log['explanation']}\n")
    print("----------------------------\nSuccess!")
else:
    print("No events occurred or advisor failed.")
