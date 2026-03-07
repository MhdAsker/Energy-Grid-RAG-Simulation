from simulation.grid import GridSimulation
import multiprocessing
import time
import sys

def run_simulation():
    print("Starting Energy Grid Simulation...")
    sim = GridSimulation()
    print("Running 24-hour cycle...")
    history = sim.run(steps=288)
    sim.summary()
    return history

def run_dashboard():
    print("\nStarting Dashboard on http://127.0.0.1:8050")
    from dashboard.app import app
    app.run(debug=False, host='127.0.0.1', port=8050)

if __name__ == '__main__':
    # Run the simulation first to see the text summary
    run_simulation()
    
    # Then start the dashboard
    run_dashboard()